#!/usr/bin/env python3
"""Shared plumbing for the kernel-trace agent (agent_v2.py).

Extracted from the retired v1 agent (agentic-rca/agent.py) on 2026-10-16, keeping only what
v2 uses: the kernel-only system prompt, the fault vocabulary, the tool schemas, result
fitting, the retrying API call, the ctf tool dispatch, and diagnosis unmasking. The v1 loop,
the four-modality tools and prompts, the one-shot baseline and the ranked-answer mode were
all study machinery and live on in the main repo's agentic-rca/.

The measurement rationale in the comments is kept on purpose - every cap and every wording
choice here was set from measured campaigns, and the numbers say why.
"""
from __future__ import annotations
import json
import os
import time

import ctf_tool
from ctf_tool import TOOL_DEF as _CTF_TOOL_DEF
from ctf_tool import TIMELINE_DEF as _CTF_TIMELINE_DEF
from ctf_tool import TIMESPAN_DEF as _CTF_TIMESPAN_DEF
from ctf_tool import LINES_DEF as _CTF_LINES_DEF
from ctf_tool import PROCDIFF_DEF as _CTF_PROCDIFF_DEF
from ctf_tool import PROCLIFE_DEF as _CTF_PROCLIFE_DEF
import config

# Tool results sent to the model are capped (the full result always stays in the transcript).
#
# This used to be a flat 6000 chars applied as `full[:SENT_CAP]` - a slice of the JSON STRING.
# Measured over the 720 q2 runs, that was doing real damage:
#
#   - 3,827 of 11,189 tool results were cut, and EVERY cut one was unparseable JSON,
#     chopped mid-number or mid-string.
#   - json.dumps preserves insertion order, so a prefix slice does not sample a result, it
#     DELETES late keys outright. ctf_proclife returns two lists; the second one,
#     `present_throughout`, reached the model in 4.7% of 742 calls.
#   - that matters because of what lands in which list. An injected stress process SPAWNS, so
#     it appears in `present_for_only_part_of_the_recording` (99.3% delivered). A CPU-capped or
#     network-degraded container was already running, so it only appears in `present_throughout`
#     (4.7% delivered). The WHERE scores split exactly along that line.
#
# Budgets below are sized to carry each tool's median result whole; anything larger is trimmed
# by DROPPING WHOLE ROWS, with a note saying so. Each cap is the observed maximum with at
# least 50% headroom; the largest prompt any model call saw was 23k tokens against a 400k
# window, so the headroom is affordable.
# ---- ABLATION SWITCH (nier-2027 pipeline ablation) -----------------------------------
# Defaults reproduce the shipped, repaired behaviour exactly: with ABL_FLAT_CAP unset,
# nothing below changes. Set it only to reintroduce the v1 delivery defect on purpose.
#
# ABL_FLAT_CAP=<n>  one flat cap for EVERY tool, applied as a prefix slice of the JSON
#                   STRING - so late keys vanish entirely and the payload reaching the
#                   model can be invalid JSON. v1 shipped 6000.
ABL_FLAT_CAP = int(os.environ.get("ABL_FLAT_CAP", "0"))
# ABL_REVERSE_KEYS=1  serialize a result's keys in reverse order. Changes NOTHING
#                   about the content - only which fields a positional bound
#                   reaches first. Lets position be manipulated directly while
#                   data, task, agent and model are held fixed.
ABL_REVERSE_KEYS = os.environ.get("ABL_REVERSE_KEYS", "0") == "1"

SENT_CAP = 30000
SENT_CAP_BY_TOOL = {
    "ctf_proclife": 60000,   # enumerates every container; coverage IS the answer. max 36,709
    "ctf_procdiff": 40000,
    "run_python": 30000,     # max 12,177, and an agent-written aggregation can be much larger
    "ctf_lines": 42000,      # raw TCP lines are fat; measured max 37,512
    "query_ctf": 20000,      # max 2,485
    "ctf_timeline": 20000,   # max 201
}

_TRUNC_NOTE = (
    "Rows were dropped to fit the reply limit. They are in the order the tool produced them, "
    "so what is missing is the tail, not a random sample. If what you need might be among the "
    "dropped rows, narrow the time range or add a filter and call this tool again. Do not treat "
    "a missing row as evidence that nothing is there."
)


def fit_result(obj, cap: int):
    """Shrink a tool result to `cap` characters without breaking JSON or silently losing a key.

    Trims the longest list fields by dropping whole rows, then grows them back as far as the
    budget allows, and records what was dropped under `_truncated` so the model can tell a
    subset from a complete answer. Returns (text, truncated, dropped_or_None).
    """
    if ABL_REVERSE_KEYS and isinstance(obj, dict):
        obj = {k: obj[k] for k in reversed(list(obj))}
    full = json.dumps(obj, default=str)
    if ABL_FLAT_CAP:
        # v1 defect, reintroduced for the ablation: ignore the per-tool budget and the row
        # structure, and slice the serialized string. Key order means late keys are deleted,
        # not sampled, and the result is usually not parseable.
        if len(full) <= ABL_FLAT_CAP:
            return full, False, None
        return full[:ABL_FLAT_CAP], True, {"_v1_prefix_slice": True}
    if len(full) <= cap:
        return full, False, None

    def prefix():
        # last resort: nothing row-shaped to trim. Keep the payload VALID json and label it.
        return (json.dumps({"_truncated_prefix": full[:max(0, cap - 400)],
                            "_note": "Result too large to send whole and it has no row list to "
                                     "trim, so this is a PREFIX of the JSON and is not itself "
                                     "complete. Narrow your query and call again."},
                           default=str), True, {"_prefix": True})

    if not isinstance(obj, dict):
        return prefix()
    rows = {k: v for k, v in obj.items() if isinstance(v, list) and len(v) > 1}
    if not rows:
        return prefix()

    def render(keep):
        t = dict(obj)
        dropped = {}
        for k, n in keep.items():
            t[k] = obj[k][:n]
            if n < len(rows[k]):
                dropped[k] = {"shown": n, "total": len(rows[k])}
        if dropped:
            t["_truncated"] = {"dropped": dropped, "note": _TRUNC_NOTE}
        return json.dumps(t, default=str), dropped

    keep = {k: len(v) for k, v in rows.items()}
    # halve whichever list currently costs the most, until the whole thing fits
    for _ in range(400):
        text, dropped = render(keep)
        if len(text) <= cap:
            break
        k = max(keep, key=lambda k: len(json.dumps(obj[k][:keep[k]], default=str)))
        if keep[k] <= 1:
            return prefix()
        keep[k] //= 2
    else:
        return prefix()
    # halving overshoots, so give each list back as many rows as still fit
    for k in sorted(keep, key=lambda k: -len(rows[k])):
        lo, hi = keep[k], len(rows[k])
        while lo < hi:
            mid = (lo + hi + 1) // 2
            trial = dict(keep)
            trial[k] = mid
            if len(render(trial)[0]) <= cap:
                lo = mid
            else:
                hi = mid - 1
        keep[k] = lo
    text, dropped = render(keep)
    return text, bool(dropped), (dropped or None)


# ---------------------------------------------------------------------------------------
# Safe paging. fit_result() above still exists ONLY to reproduce the v1 defect under
# ABL_FLAT_CAP for the published ablation (nier-2027/DESIGN.md) - it is frozen, not to be
# changed. This is the real fix: no tool result is ever silently cut. If a result does not
# fit, the agent is handed page 1 and told exactly how to ask for the rest, and told, in
# words it cannot misread, the moment there is nothing left to ask for.
#
# Default ON. Set SAFE_PAGING=0 to fall back to the old one-shot fit_result() everywhere
# (useful only for reproducing old behaviour; there is no reason to turn it off otherwise).
SAFE_PAGING = os.environ.get("SAFE_PAGING", "1") == "1"

PAGE_PARAM = {
    "type": "integer",
    "description": (
        "Which page of THIS result to read. Starts at 1. If the last reply said more data "
        "remains, call this same tool again with the SAME other arguments and page set one "
        "higher. Never guess what a later page contains - ask for it."
    ),
}


def add_paging(schema: dict) -> dict:
    """Add the `page` parameter to a tool schema. Skipped for tools that do not return a
    result to read (submit_diagnosis, note_finding) - paging a write has no meaning."""
    if schema.get("name") in ("submit_diagnosis", "note_finding", "submit_plan",
                               "submit_review"):
        return schema
    schema = dict(schema)
    params = dict(schema.get("parameters") or {})
    props = dict(params.get("properties") or {})
    props["page"] = PAGE_PARAM
    params["properties"] = props
    schema["parameters"] = params
    return schema


def _page_units(obj: dict) -> dict:
    """Which fields of a result are safe to page, and how they split into rows.

    A list splits at its own item boundaries. A long string with line breaks splits at line
    boundaries. Anything else (numbers, short strings, one-line notes) is left alone and
    repeated on every page whole, because it is small and the model needs it for context
    every time - things like "how_to_read" or "n_containers_seen".
    """
    units = {}
    for k, v in obj.items():
        if isinstance(v, list) and len(v) > 1:
            units[k] = v
        elif isinstance(v, str) and len(v) > 2000 and "\n" in v:
            units[k] = v.split("\n")
    return units


def page_result(obj, page: int, cap: int, state: dict):
    """Return page `page` of `obj`, bounded to `cap` characters, never splitting a row or a
    line in half. `state` persists across calls for one (tool, same-other-arguments) key -
    the caller owns looking it up; this function only reads and writes it.

    Returns (text, complete): complete is True once every field has been fully shown, across
    however many pages it took - the model's unambiguous "stop asking" signal.
    """
    page = max(1, int(page or 1))
    if page == 1:
        state.clear()
        state["offsets"] = {}
        state["last_page"] = 0

    if not isinstance(obj, dict):
        return json.dumps(obj, default=str), True

    units = _page_units(obj)
    if not units:
        full = json.dumps(obj, default=str)
        if len(full) <= cap:
            return full, True
        # Too big, and nothing to page on safely. The honest answer is "ask differently",
        # never a byte slice - a byte slice is exactly the defect this file exists to avoid.
        return json.dumps({
            "_note": ("This result has no rows or lines to page on safely, and does not fit "
                      "whole (%d characters, limit %d). Narrow the query - a smaller time "
                      "range or a tighter filter - instead of asking for another page; there "
                      "is no safe way to cut this one.") % (len(full), cap),
        }, default=str), True

    expected_next = state.get("last_page", 0) + 1
    if page != expected_next:
        return json.dumps({
            "_note": ("Pages must be read in order. The next page of THIS result is page "
                      "%d. Call again with page: %d - not %d.")
                     % (expected_next, expected_next, page),
        }, default=str), False

    offsets = state["offsets"]
    for k in units:
        offsets.setdefault(k, 0)

    def window(take):
        out = dict(obj)
        progress = {}
        for k, items in units.items():
            start = offsets[k]
            chunk = items[start:start + max(0, take.get(k, 0))]
            out[k] = chunk if isinstance(obj[k], list) else "\n".join(chunk)
            progress[k] = {"shown_this_page": len(chunk),
                           "shown_so_far": start + len(chunk), "total": len(items)}
        return out, progress

    take = {k: len(v) - offsets[k] for k, v in units.items()}
    for _ in range(400):
        out, progress = window(take)
        if len(json.dumps(out, default=str)) <= cap:
            break
        k = max(take, key=lambda k: take[k])
        if take[k] <= 1:
            take[k] = 0
            if all(v == 0 for v in take.values()):
                break
        else:
            take[k] //= 2

    for k in units:
        offsets[k] += progress[k]["shown_this_page"]
    state["last_page"] = page
    complete = all(offsets[k] >= len(units[k]) for k in units)

    if complete:
        note = ("Page %d. You have now seen ALL rows/lines in every field of this result. "
                "There is nothing more to ask for.") % page
    else:
        remaining = {k: p["total"] - p["shown_so_far"] for k, p in progress.items()
                     if p["total"] - p["shown_so_far"] > 0}
        note = ("Page %d. More data remains: %s. Call this SAME tool with the SAME other "
                "arguments and page: %d to continue.") % (page, remaining, page + 1)
    out["_page"] = {"page": page, "progress": progress, "note": note}
    return json.dumps(out, default=str), complete


# fault vocabulary the agent must choose from (aligns with ground_truth families for scoring)
FAULT_TYPES = [
    "cpu_saturation", "memory_pressure", "disk_io", "network_latency", "db_latency",
    "dependency_outage", "error_storm", "noisy_neighbor", "cpu_throttling",
    "memory_limit", "service_network", "queue_backlog", "normal",
    # Added 29-09 after conn_pool_exhaustion scored 0/60: there was no word for it, so the
    # agent said "other" 33 times and was marked wrong every time. A label the agent cannot
    # utter makes the tally meaningless.
    "conn_pool_exhaustion", "deadlock", "lock_contention", "priority_inversion",
    # Added 03-11 for bare-metal / embedded hosts (switch and router line cards). The five
    # partner line-card traces were CPU-scheduling faults with no word in this list, so every verdict was
    # "normal" or a wrong microservice label. Blueprints 8-11 under latency/ carry these.
    "cpu_starvation", "syscall_stall", "irq_imbalance",
    # Added 03-11 with blueprint 12: a service out of file descriptors (EMFILE + restart loop).
    "fd_exhaustion",
    # Added 11-11 with blueprints 13 and 16 (deadlock / dependency_outage already listed).
    "fork_storm", "anomaly_disk",
    # Added 16-11 for the five code_* families. Without them the first logs+code pilot could
    # not have been right: the nearest labels were lock_contention and fd_exhaustion.
    "lock_held_across_io", "n_plus_one_query", "event_loop_block", "unbounded_memory_growth",
    "serial_work",
    # Added 01-12-2026: every blueprint's own fault_type (blueprint.yaml) that the agent could not say.
    # 54 of the 69 catalog problems had no label here, so the right answer was not in the list.
    "svc_cpu_cap", "svc_mem_cap", "svc_net", "packet_drop", "resource_abuse", "data_exfiltration",
    "nagle_delayed_ack", "dns_delay", "code_n_plus_one", "code_unbounded_cache",
    "code_lock_contended", "svc_cpuset", "disk_full", "port_exhaustion", "pid_limit",
    "db_table_lock", "slow_client", "net_bandwidth", "cpu_weight", "port_scan", "code_thread_leak",
    "code_spin_loop", "code_large_payload", "code_regex_backtrack", "rt_hog", "mtu_blackhole",
    "login_bruteforce", "unexpected_exec", "code_ctxswitch_storm", "slow_reader", "code_conn_churn",
    "net_reorder", "code_fd_leak", "code_zombie_procs", "code_blocking_wait", "code_chatty_calls",
    "net_latency", "dns_delay_jvm", "slow_query", "code_rate_limit", "code_unbounded_queue",
    "syn_flood", "fsync_storm", "io_stall", "listen_overflow", "crash_loop", "retry_storm",
    "gc_pause", "db_deadlock", "slow_consumer",
    # Added 01-12-2026: every catalog problem name and every outcome-level fault_type in the yamls.
    "anomaly_cpu", "anomaly_mem", "anomaly_net", "code_event_loop_block", "code_lock_across_io", "code_serial_awaits", "mem_cap", "slow_db",
    # Added 10-12-2026: v4 batches 3-4, blueprints 65-74.
    "slow_device", "io_cap", "page_cache_stolen", "swap_thrash", "compound", "file_scan", "bad_port", "wrong_dns",
    "inode_full", "writeback_throttle",
]

FAULT_VOCAB = (
    "FAULT TYPES (operational definitions — pick the closest):\n"
    "- cpu_saturation: host-wide CPU pressure; an extra workload or spike consumes host CPU, many "
    "services see contention.\n"
    "- noisy_neighbor: a co-tenant workload consumes host resources while user-facing KPIs stay "
    "near-normal; contention shows mainly in kernel scheduling signals.\n"
    "- disk_io: host disk saturated (host io_time / block latency up, all disk users affected).\n"
    "- memory_pressure: host memory exhausted (reclaim/writeback activity, available memory "
    "collapsing, swap).\n"
    "- network_latency: host-wide network delay/loss (cross-service calls slow everywhere, no "
    "single culprit path).\n"
    "- db_latency: a DATASTORE answers slowly (callers slow on DB calls; the datastore shows "
    "external/IO wait or induced latency WITHOUT cpu/memory saturation). Prefer this over "
    "dependency_outage when the slow component is a database and traffic still succeeds.\n"
    "- dependency_outage: a dependency is DOWN or FROZEN — calls to it hang to timeout or fail "
    "with connection errors and it produces little/no successful traffic (not merely slow).\n"
    "- error_storm: a service returns bursts of application errors/5xx; latency only moderately "
    "affected.\n"
    "- cpu_throttling: ONE service pinned by its CPU limit (its throttled-seconds jump; only it "
    "slows).\n"
    "- memory_limit: ONE service hits its memory cap (GC pressure/OOM kills/restarts at a flat "
    "memory ceiling).\n"
    "- service_network: ONE service's network path is degraded (only traffic through it is "
    "slow/lossy; host network fine).\n"
    "- queue_backlog: an async queue/consumer silently backs up (producer healthy, consumer "
    "idle/lagging, backlog grows; few user-visible errors).\n"
    "- conn_pool_exhaustion: a caller's connection pool is used up - its threads queue for a "
    "free connection while the server side sits idle.\n"
    "- lock_contention: many threads fight over one lock - MANY SHORT futex waits on one "
    "address; the holder keeps running while others queue.\n"
    "- priority_inversion: a high-priority thread waits on a lock held by a LOW-priority thread "
    "that cannot run because medium-priority threads take its CPU - FEW LONG futex waits, and "
    "the holder is runnable-but-not-running during them.\n"
    "- deadlock: threads wait on each other forever - futex waits that never return while the "
    "process stays alive and goes silent.\n"
    "- fork_storm: ONE workload creates new PROCESSES (not threads) far faster than before - "
    "sched_process_fork with child_pid == child_tid at tens per second from one namespace.\n"
    "- anomaly_disk: ONE process floods the disk - most block_rq_issue requests are its own, other "
    "writers' I/O latency rises and threads spend time in D state.\n"
    "- fd_exhaustion: ONE service's process hit its open-file limit (RLIMIT_NOFILE): accept4/"
    "socket/openat return EMFILE (ret = -24) for that process only, usually followed by its "
    "restart loop; callers see refused connections. Not a peer refusing (that is conn_pool).\n"
    "- cpu_starvation: ONE latency-sensitive thread is runnable but keeps waiting for a CPU "
    "behind a crowd of same-or-higher-priority threads on its core (long runqueue waits, low "
    "run time), often while other cores sit idle. Bare-metal / embedded hosts; the fix is "
    "priority or placement, not a cgroup.\n"
    "- syscall_stall: ONE thread sits inside ONE system call (fork/clone, mmap, ioctl, open...) "
    "for tens of milliseconds, repeatedly, and the threads that depend on it freeze meanwhile "
    "(siblings of the same process, or threads it must wake).\n"
    "- irq_imbalance: interrupt or softirq work (typically network RX) piles onto one CPU, "
    "starving the threads placed on that CPU or on its SMT sibling.\n"
    "- lock_held_across_io: a defect in ONE service's code - a mutex is held across a blocking "
    "call (a database query, a network call), so its requests run one at a time. Its threads "
    "queue on ONE futex address for about one round trip each, its CPU stays LOW, and its "
    "per-request latency grows with the number of concurrent requests. The datastore is "
    "healthy. Unlike lock_contention, nobody is busy: the holder is asleep in I/O.\n"
    "- n_plus_one_query: a defect in ONE service's code - one request issues one extra "
    "datastore query per row. Round trips to the datastore per request multiply (many small "
    "send/recv pairs on the same connection) while each query is fast and the datastore is "
    "healthy.\n"
    "- event_loop_block: a single-threaded runtime (Node.js) does long SYNCHRONOUS CPU work "
    "inside a request handler. Its main thread sits on a CPU for long unbroken stretches and "
    "the whole service stops answering, including requests that never touch that code; its "
    "callers see timeouts, resets or their own resource limits.\n"
    "- serial_work: a request handler does work one item at a time (or busy-waits) that could "
    "run concurrently - short, repeated CPU stretches on the main thread per request, latency "
    "that grows linearly with load, the service still answers.\n"
    "- unbounded_memory_growth: ONE process keeps memory it never frees (a cache or list with "
    "no eviction): its memory grows with every request - steady page faults / mmap / brk, GC "
    "work rising - with no limit change on the container.\n"
    "- svc_cpu_cap: a CPU cap on one service (svc_cpu_cap) (blueprint 1).\n"
    "- svc_mem_cap: a memory cap on one service (svc_mem_cap), or one process that takes the host's memory (anomaly_mem) (blueprint 4).\n"
    "- svc_net: a degraded network path of one service (svc_net), or queues that drop on many senders (host-wide) (blueprint 5).\n"
    "- packet_drop: packet drops on a host (blueprint 7).\n"
    "- resource_abuse: someone else's compute on our machine (resource abuse) (blueprint 18).\n"
    "- data_exfiltration: one process pushes a lot of data out, one way (bulk transfer) (blueprint 19).\n"
    "- nagle_delayed_ack: requests are slow by one fixed timer and nothing is busy (Nagle + delayed ACK) (blueprint 20).\n"
    "- dns_delay: name lookups time out and are sent again (unreliable resolver) (blueprint 21).\n"
    "- code_n_plus_one: a service makes more calls to a healthy dependency per request (N+1 queries) (blueprint 23).\n"
    "- code_unbounded_cache: the memory of one process only grows (a leak, or a cache with no limit) (blueprint 24).\n"
    "- code_lock_contended: requests wait inside one service, and nothing else explains it (a lock held too long) (blueprint 25).\n"
    "- svc_cpuset: one container runs on far fewer CPUs than before (cpuset too small) (blueprint 26).\n"
    "- disk_full: a container's disk is full (writes fail with no space) (blueprint 27).\n"
    "- port_exhaustion: a container has no free local port (connects fail with EADDRNOTAVAIL) (blueprint 28).\n"
    "- pid_limit: a container has reached its task limit (thread creation fails) (blueprint 29).\n"
    "- db_table_lock: queries wait inside the database, and nothing else explains it (a table lock) (blueprint 30).\n"
    "- slow_client: slow clients hold a service's worker threads (thread pool exhaustion) (blueprint 31).\n"
    "- net_bandwidth: packets wait at one container's interface (a rate limit, or a fixed delay) (blueprint 32).\n"
    "- cpu_weight: one container waits for CPU far more than the others (a low CPU weight on a busy host) (blueprint 33).\n"
    "- port_scan: one address tries very many ports (a port scan from inside the stack) (blueprint 34).\n"
    "- code_thread_leak: one process starts threads that never end (a thread leak) (blueprint 35).\n"
    "- code_spin_loop: threads of one service stay on the CPU without system calls (a busy-wait) (blueprint 36).\n"
    "- code_large_payload: one service's answers became much larger with the same number of calls (blueprint 37).\n"
    "- code_regex_backtrack: one thread of a single-threaded service stalls on the CPU now and then (a backtracking regular expression) (blueprint 38).\n"
    "- rt_hog: one CPU is held by a real-time task (blueprint 39).\n"
    "- mtu_blackhole: large packets to one service are dropped and small ones pass (an MTU black hole) (blueprint 40).\n"
    "- login_bruteforce: a new stream of error messages in one service's log (here: failed logins) (blueprint 41).\n"
    "- unexpected_exec: programs never seen in a container start there (a shell in a service) (blueprint 42).\n"
    "- code_ctxswitch_storm: one process has hundreds of threads that wake up all the time (blueprint 43).\n"
    "- slow_reader: a peer reads so slowly that the sender must stop (blueprint 44).\n"
    "- code_conn_churn: a client opens a new connection for every call (blueprint 45).\n"
    "- net_reorder: packets of one sender leave out of order (blueprint 46).\n"
    "- code_fd_leak: one process opens files and does not close them (blueprint 47).\n"
    "- code_zombie_procs: a program never collects its child processes (blueprint 48).\n"
    "- code_blocking_wait: a busy thread keeps stopping for one fixed time (blueprint 49).\n"
    "- code_chatty_calls: a caller makes several calls where one would do, and slows the callee (blueprint 50).\n"
    "- net_latency: every packet of one sender waits one fixed time (blueprint 51).\n"
    "- dns_delay_jvm: a Java service's name lookups time out (blueprint 52).\n"
    "- slow_query: one kind of query got expensive in a database (blueprint 53).\n"
    "- code_rate_limit: a service's own rate limit trips its circuit breaker (blueprint 54).\n"
    "- code_unbounded_queue: a client releases its calls from a timer (an in-process queue) (blueprint 55).\n"
    "- syn_flood: a stream of connection attempts that are never completed (SYN flood) (blueprint 56).\n"
    "- fsync_storm: a process that forces every small write to disk (fsync storm) (blueprint 57).\n"
    "- io_stall: a disk writer whose writes stop for seconds at a time (I/O stall) (blueprint 58).\n"
    "- listen_overflow: a server that accepts connections slower than clients connect (accept backlog) (blueprint 59).\n"
    "- crash_loop: a program that is started again and again and fails each time (crash loop) (blueprint 60).\n"
    "- retry_storm: a client that gives up on its calls after a fixed time and calls again (retry storm) (blueprint 61).\n"
    "- gc_pause: a garbage-collected program that spends much more time collecting (GC pressure) (blueprint 62).\n"
    "- db_deadlock: database clients whose waits end at whole multiples of one timeout (database deadlock) (blueprint 63).\n"
    "- slow_consumer: a consumer that has fallen behind its producer (slow consumer) (blueprint 64).\n"
    "- slow_device: the device under a writer takes longer for every I/O; its syncs slow by the same amount (blueprint 65).\n"
    "- io_cap: an I/O limit on one writer's cgroup holds its I/O back before the device; the device stays fast (blueprint 66).\n"
    "- page_cache_stolen: a neighbour in the same memory group pushes a service's cached files out; it reads them from disk again (blueprint 67).\n"
    "- swap_thrash: a process's own memory is swapped out and read back again and again (blueprint 68).\n"
    "- compound: two faults at once - a CPU cap on a service AND a new connection for every call (blueprint 69).\n"
    "- file_scan: a known process starts reading many files it never read before (unusual file access) (blueprint 70).\n"
    "- bad_port: a client pointed at a port where nothing listens; its connects are refused while the dependency is fine (blueprint 71).\n"
    "- wrong_dns: a dependency's name resolves to a wrong address; connects to it hang and fail (blueprint 72).\n"
    "- inode_full: a file system out of inodes while space is free; new files fail, writes go on (blueprint 73).\n"
    "- writeback_throttle: the host's dirty-page limit is too low; a writer waits inside write() at the limit (blueprint 74).\n"
    "- anomaly_cpu: host-wide CPU stress from an extra workload: every core busy, many services wait (same family as cpu_saturation).\n"
    "- anomaly_mem: host-wide memory stress: one large consumer, host reclaim, many services slow (same family as memory_pressure).\n"
    "- anomaly_net: host-wide network degradation: many unrelated senders drop or delay packets, not one service's path (same family as network_latency).\n"
    "- code_event_loop_block: a code defect: long synchronous work blocks a single-threaded event loop (same as event_loop_block).\n"
    "- code_lock_across_io: a code defect: a mutex held across a blocking call (same as lock_held_across_io).\n"
    "- code_serial_awaits: a code defect: work done one item at a time that could run concurrently (same as serial_work).\n"
    "- mem_cap: a memory cap on one program or container: reclaim inside its own cgroup (same as svc_mem_cap).\n"
    "- slow_db: a database answers slowly while its callers wait (same as db_latency).\n"
    "- normal: no injected fault evident.\n"
    "\n"
)

# The kernel-only system prompt. The agent is handed a raw LTTng kernel trace and nothing
# else - no alert, no incident window, no baseline. agent_v2 patches the tool count and
# enumeration in this text (and asserts on the exact wording), so CHANGING A WORD HERE IS A
# BREAKING CHANGE - run agent_v2's asserts after any edit.
KO_HEAD = (
    "You are a senior SRE handed ONE raw kernel trace from a microservice host. Nobody has "
    "told you whether anything went wrong, when, or where. There is no alert, no known "
    "incident window, and no pre-computed baseline. Finding all of that is the job.\n"
    "\n"
    "YOUR ONLY EVIDENCE is the LTTng kernel trace, through six tools. Three count things: "
    "ctf_timespan (how long the recording is), ctf_timeline (one event counted across the "
    "whole recording, bucketed, as a bar chart) and query_ctf (counts, rates and the "
    "processes responsible, over a range YOU choose). Two look at WHO rather than how much: "
    "ctf_proclife (when each process first and last appears) and ctf_procdiff (which "
    "processes differ between two ranges you pick). One shows the raw record: ctf_lines "
    "(real event lines with all their fields, over a narrow range). There are deliberately "
    "no metrics, logs or spans. That is the dataset, not a gap in it: never treat a missing "
    "modality as evidence that nothing happened.\n"
    "\n"
    "WHAT A PROCESS NAME DOES AND DOES NOT TELL YOU. Every event carries a pid_ns, and one "
    "pid_ns is one container. The same procname under two different pid_ns values is two "
    "different containers, so a runtime name - java, node, python3 - is almost never one "
    "thing: this host runs several Java services and the kernel calls every one of them "
    "`java`. If you answer with a bare runtime name you have found a signal and have NOT "
    "said where it is. Use pid_ns to separate them, and say which pid_ns you mean. You will "
    "not be able to read a service NAME out of the trace - the kernel does not record one - "
    "so identifying the specific container, and describing what it runs and how it behaves, "
    "is the most precise honest answer available. That is far better than falling back to "
    "`host`, which claims the whole machine is at fault.\n"
    "\n"
    "TWO KINDS OF CHANGE, AND YOU MUST CHECK BOTH. A problem can show up as a change in HOW "
    "MUCH is happening - event rates step up or collapse - or as a change in WHO is doing "
    "it, where a process appears or disappears and the totals barely move. Searching only "
    "for the first kind is the commonest way to get this wrong, because when a heavy "
    "workload STOPS, the backlog drains and the totals jump: the biggest step in a count "
    "chart is often the RECOVERY, sitting just after the problem, not the problem itself. "
    "If your candidate window begins at a rise in totals, check what was happening just "
    "BEFORE that rise.\n"
    "\n"
    "METHOD:\n"
    "1. ORIENT: ctf_timespan first, so you know the real start and end. Every later range "
    "must sit inside it. Timestamps are UTC.\n"
    "2. WHO CHANGED: ctf_proclife across the whole recording. Any process present for only "
    "part of it marks two boundaries - when it arrived and when it left - and those are "
    "candidate incident edges that no count chart will show you. Plenty of short-lived "
    "processes are routine, so treat these as candidates, not findings.\n"
    "3. HOW MUCH CHANGED: ctf_timeline on a few unrelated events (for example sched_switch, "
    "sched_wakeup, block_rq_issue, net_dev_xmit) across the FULL span. A change in ONE series "
    "that the others do not share points at whatever produces that event. A change shared by "
    "ALL of them needs care, and the direction matters: everything RISING together is often "
    "just more work arriving, but everything FALLING together is not - a host starved of CPU, "
    "a saturated disk or a degraded network makes the whole machine do less, and a "
    "synchronised collapse followed by a synchronised recovery is a perfectly ordinary "
    "signature for a host-wide fault. Do not reject a candidate window merely because several "
    "event types move together; ask what else would explain them all moving at once, and say "
    "which explanation you chose and why.\n"
    "4. PIN IT DOWN: ctf_procdiff between a range you suspect and a range you believe is "
    "quiet. What is in one and absent from the other is the strongest single signal you "
    "have. Say which range you treated as quiet and why - if that range overlaps the "
    "problem, everything downstream of it is wrong.\n"
    "5. FIND THE WHY, from the mechanism the kernel actually recorded: on-CPU saturation "
    "(sched_switch churn, one process monopolising), CPU starvation (long sched_wakeup to "
    "sched_switch delay), disk wait (block_rq_issue/block_rq_complete latency), network "
    "(net_dev_xmit/netif_receive_skb), lock or futex contention, memory reclaim, or a "
    "process exiting and respawning. Read a few raw lines with ctf_lines before you commit "
    "- counts alone can mislead.\n"
    "6. CONFIRM OR REJECT: state which check would have falsified your conclusion and "
    "whether you ran it. If the evidence genuinely shows a healthy system, say so - but "
    "only after looking across the whole span, not because a tool came back empty.\n"
    "7. Then submit_diagnosis, with the window you derived and the evidence for it.\n"
    "\n"
)

KO_RULES = (
    "RULES: root_cause_service is the culprit as it appears in the kernel trace - the process "
    "or container name itself when one workload is responsible, or 'host' for a host-wide "
    "resource cause with no single visible culprit. Kernel process names are truncated to 15 "
    "characters; report what you saw. Distinguish victims (processes waiting) from the culprit "
    "(the process consuming). incident_window must come from your own evidence: an invented "
    "window is worse than 'unknown'. Never guess a fault type before you have located a change "
    "in time and attributed it to a process. When the evidence names a THREAD - a comm with its "
    "tid in sched_switch - put it in culprit_thread / victim_thread as 'comm tid N (prio P)': "
    "a thread name is the most useful thing an engineer can read in your verdict."
)

_SUBMIT_DEF = {
    "name": "submit_diagnosis",
    "description": ("Commit the final verdict: WHAT went wrong, WHERE, and WHEN. The window is "
                    "part of the answer, not a detail - you were not told when the incident "
                    "was and finding it is half the job."),
    "parameters": {"type": "object", "properties": {
        # Free text FIRST, and it is the field a human actually reads. The enum below is a
        # convenience for tallying, not the answer.
        "what_is_wrong": {"type": "string", "description":
                          "In your own words, 1-3 plain sentences: what is happening, to what, "
                          "and why you think so. Do not just repeat the fault_type label. If "
                          "nothing appears wrong, say that and why."},
        # A process name is not a location. Measured on the svc_net blueprint-v4 run: the
        # agent computed the per-container ranking in 6 of 6 given-arm cells and then answered
        # `java` or `host`. When the culprit is a container, the pid_ns is required.
        "root_cause_service": {"type": "string", "description":
                               "WHERE the problem comes from, named as it appears in the "
                               "trace. If you have narrowed it to ONE container, you MUST "
                               "give its pid_ns - write it as 'procname in pid_ns NNNNNNNNNN'. "
                               "A bare runtime name like 'java' or 'node' does NOT locate "
                               "anything, because several different services run under each "
                               "of those names. Use 'host' only when the cause is host-wide "
                               "with no single culprit container. Kernel process names are cut "
                               "to 15 characters - give what you saw. On a host WITHOUT "
                               "containers (one pid_ns everywhere) name the thread instead: "
                               "'comm tid N'."},
        "culprit_kind": {"type": "string",
                         "enum": ["process", "thread", "container", "service", "host", "unknown"],
                         "description": "what kind of thing you just named. Use 'container' "
                                        "only if root_cause_service carries a pid_ns; 'thread' "
                                        "when one thread (comm + tid) is the cause."},
        # Thread naming. Measured on five switch/router traces: the culprit threads (the comms
        # thread, a status thread, ksoftirqd/0) were in the tool output every time and the verdict never
        # carried them. Required since 03-11 (see the required list below).
        "culprit_thread": {"type": "string", "description":
                           "the thread (or process) CAUSING it, as 'comm tid N (prio P)' exactly "
                           "as sched_switch names it; 'none' when the cause is host-wide or not a "
                           "thread."},
        "victim_thread": {"type": "string", "description":
                          "the thread(s) that SUFFER (wait, stall, drop), same form. When several "
                          "threads suffer from the same cause (a crowded core starves every "
                          "thread on it; a stall freezes several siblings), list ALL of them, "
                          "comma-separated, the worst first - the operator knows which one carries "
                          "the symptom. 'none' only if nothing identifiable suffers. Never the "
                          "same thread as culprit_thread."},
        # "other" is allowed: the fixed list was written for a four-modality view and some of
        # its distinctions are not separable from a kernel trace alone. A wrong label hides a
        # correct understanding; what_is_wrong is what gets read.
        "fault_type": {"type": "string", "enum": list(FAULT_TYPES) + ["other"],
                       "description": ("closest match from the list. Pick 'other' if none of "
                                       "them fits what you actually saw - that is not a "
                                       "failure, and what_is_wrong is where you say what it "
                                       "was.")},
        "culprit_code": {"type": "string", "description":
                         "ONLY when a code repository is connected and the fault is in "
                         "application code: 'path:line function'. Otherwise 'none'."},
        "evidence": {"type": "string", "description":
                     "How you found it: which tool calls, which ranges you compared, and what "
                     "the decisive numbers were. Someone should be able to repeat your steps."},
        "confidence": {"type": "number", "description": "0..1"},
        # WHEN. Nothing told the agent this; it has to be derived from the trace, which is why
        # window_evidence is required alongside it - a guessed range that happens to overlap
        # is not a finding, and the two fields together let a human tell them apart.
        "incident_window": {"type": "string", "description":
                            "the time range the anomaly occupies, as 'HH:MM:SS - HH:MM:SS' in "
                            "trace clock time. Say 'unknown' if the evidence does not support "
                            "a range - a wrong window is worse than an admitted gap."},
        "window_evidence": {"type": "string", "description":
                            "what made you choose that range: which event, which tool call, "
                            "what changed at the boundary"}},
        # culprit_thread / victim_thread became required on 03-11: left optional, the model
        # skipped them on a correct cpu_starvation verdict whose prose named every thread
        # (card B, second pass). 'none' is always a valid value, so container runs lose nothing.
        "required": ["what_is_wrong", "root_cause_service", "culprit_kind", "fault_type",
                     "evidence", "confidence", "incident_window", "window_evidence",
                     "culprit_thread", "victim_thread"]},
}

KERNEL_ONLY_TOOLS = ("ctf_timespan", "ctf_timeline", "query_ctf", "ctf_lines",
                     "ctf_procdiff", "ctf_proclife", "submit_diagnosis")


def tool_defs():
    """The kernel-only tool schemas: the six raw-trace tools plus submit_diagnosis."""
    return [dict(t) for t in (_CTF_TIMESPAN_DEF, _CTF_TIMELINE_DEF, _CTF_TOOL_DEF,
                              _CTF_LINES_DEF, _CTF_PROCDIFF_DEF, _CTF_PROCLIFE_DEF,
                              _SUBMIT_DEF)]


def unmask_diagnosis(diagnosis, guard, tr=None):
    """Bring a submitted verdict back to real names."""
    if diagnosis is None or not config.MASK_NAMES:
        return diagnosis
    submitted = json.loads(json.dumps(diagnosis, default=str))
    diagnosis["root_cause_service"] = guard.unmask(diagnosis.get("root_cause_service"))
    diagnosis["evidence"] = guard.unmask_text(diagnosis.get("evidence"))
    if tr is not None and submitted != diagnosis:
        tr.event("unmask", submitted=submitted, unmasked=diagnosis, mapping=guard.mapping())
    return diagnosis


# transient provider failures worth retrying: rate limits, 5xx, timeouts, and the Azure/OpenAI
# reasoning-model "invalid_prompt" policy flag (fires intermittently on telemetry-heavy turns —
# an identical retry usually passes). Persistent failures still raise → recorded as an error row.
_RETRYABLE = ("429", "rate limit", "rate_limit", "500", "502", "503", "504", "timeout",
              "overloaded", "invalid_prompt")


class ProviderError(RuntimeError):
    """A provider returned 200 with an error body instead of a completion.

    OpenRouter does this for rate limits and upstream failures: HTTP is fine, `choices` is null
    and the real status sits in `error.code`. The SDK cannot raise on that, so nothing retried
    and a whole 120-cell matrix died on 'NoneType is not subscriptable'. Raising here puts it
    back on the path api_call already handles.
    """


def checked(r):
    """Return the response, or raise if the provider smuggled an error into a 200."""
    if getattr(r, "choices", None):
        return r
    err = getattr(r, "error", None) or {}
    if not isinstance(err, dict):
        err = {"message": str(err)}
    raise ProviderError("provider returned no choices: code=%s %s"
                        % (err.get("code"), str(err.get("message"))[:200]))


def api_call(call, tr, step, tries: int = 6):
    """Call the provider with retries on the transient failures in _RETRYABLE."""
    for attempt in range(tries):
        try:
            return call()
        except Exception as e:
            msg = repr(e).lower()
            if attempt == tries - 1 or not any(t in msg for t in _RETRYABLE):
                raise
            tr.event("api_retry", step=step, attempt=attempt + 1, error=repr(e)[:300])
            # A TOKEN rate limit is a budget refilling over about a minute, not a momentary
            # blip: 2/4/8 s put all three retries inside the same exhausted window and every
            # one failed. Back off on a scale that can outlast the limit.
            rate = "429" in msg or "rate limit" in msg or "rate_limit" in msg
            time.sleep((20 * 2 ** attempt) if rate else (2 * 2 ** attempt))


def run_tool(run_dir: str, name: str, args: dict):
    """Dispatch one kernel-trace tool against the run directory. Returns (result, bytes).

    procname is a kernel comm, not a service alias, so nothing here is unmasked - leakguard
    aliases services; the trace records the process names the kernel saw.
    """
    if name == "ctf_timespan":
        # LTTng layouts differ per collector (kernel/kernel vs trace/kernel) - find the
        # folder that holds `metadata` instead of assuming the StrataTrace layout.
        sub = "kernel/kernel"
        for root, dirs, files in os.walk(run_dir):
            if "metadata" in files:
                sub = os.path.relpath(root, run_dir)
                break
        return ctf_tool.ctf_timespan(run_dir, ctf_subdir=sub), 0
    if name == "ctf_timeline":
        return ctf_tool.ctf_timeline(
            run_dir, event=args.get("event") or "",
            buckets=args.get("buckets", 30), procname=args.get("procname")), 0
    if name == "query_ctf":
        return ctf_tool.query_ctf(
            run_dir, event=args.get("event") or "",
            begin=args.get("begin"), end=args.get("end"),
            buckets=args.get("buckets") or 0,
            procname=args.get("procname")), 0
    if name == "ctf_lines":
        return ctf_tool.ctf_lines(
            run_dir, event=args.get("event") or "",
            begin=args.get("begin") or "", end=args.get("end") or "",
            n=args.get("n", 10), procname=args.get("procname"),
            contains=args.get("contains")), 0
    if name == "ctf_procdiff":
        return ctf_tool.ctf_procdiff(
            run_dir,
            begin_a=args.get("begin_a") or "", end_a=args.get("end_a") or "",
            begin_b=args.get("begin_b") or "", end_b=args.get("end_b") or "",
            event=args.get("event") or ".", top=args.get("top") or 20), 0
    if name == "ctf_proclife":
        return ctf_tool.ctf_proclife(
            run_dir, min_events=args.get("min_events") or 1000,
            event=args.get("event") or "."), 0
    return {"error": f"unknown tool {name}"}, 0
