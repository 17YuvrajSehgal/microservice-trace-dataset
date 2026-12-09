#!/usr/bin/env python3
"""Anti-leakage guard — stops the agent being told the answer by naming conventions.

Two label-leak channels exist in any injected-fault dataset and both are closed here:
  1. Run IDs encode the fault ("tt_slow_db_aggressive_steady_r1") → the agent is given an
     opaque alias ("incident-3fa2b1c9") instead (see agent.py).
  2. Injection tooling names its containers after the fault (anomaly-cpu-stress,
     noisy-neighbor, toxiproxy) → Guard.mask_obj() pseudonymizes fault-vocabulary
     container/service identifiers in every tool result BEFORE it reaches the model
     ("container-a1b2c3", deterministic sha1 so the alias is stable within and across runs).

What is deliberately NOT masked (documented realism boundary, not a leak):
  * real service names (mysql, catalogue, ts-order-service) — they are the answer space;
  * long free-text log/digest lines — only exact known injection names are substring-replaced
    there; process signatures like "stress-ng" remain, because seeing a co-tenant's processes
    is legitimate SRE evidence (it reveals a synthetic workload, not which fault was injected);
  * the incident window — the standard "an alert fired at [t0,t1]" RCA assumption.

A third channel (added 02-12-2026): the v4 test programs of batch 2 are NAMED after their fault
(deadlock_c, crashloop_go, gcpause_go, ...) and some name their threads by role (dl_wrong_order,
sc_consumer; high/low/mid1/mid2 in priority inversion). Found by listing every process/thread name in
the 422 v4 indexes. Each such name gets its OWN stable alias "program-xxxxxx" (it is the victim or the
culprit, so the agent must still be able to point at it); unmask() gives the real name back for
scoring. "high" and "low" are ordinary words, so they are masked only where they are a process or
thread name: an event field (comm = "low") or a result field named like one (procname, comm, ...).

The agent answers in alias space; unmask() translates back before scoring, so scoring and
the non-LLM baselines are untouched. Toggle: RCA_MASK_NAMES=0 (config.py) — keeping the
unmasked condition runnable lets us QUANTIFY how many points the naming giveaway is worth.
Verification: audit_leakage.py scans finished transcripts for leak tokens.
"""
from __future__ import annotations
import hashlib
import re

# exact injection-infrastructure names (both apps share the fault recipes)
KNOWN_BAD = [
    "anomaly-cpu-stress", "anomaly-mem-stress", "anomaly-disk-stress",
    "noisy-neighbor", "toxiproxy",
]
# any identifier-shaped token built from fault vocabulary (catches compose-prefixed variants)
_VOCAB = re.compile(
    r"(?i)^[\w.-]{0,60}(stress|neighbor|aggressor|chaos|inject|anomaly|toxiproxy)[\w.-]{0,60}$")
# free-text substring replacement is restricted to the exact known names (never mangles prose)
_KNOWN_SUB = re.compile("|".join(re.escape(k) for k in sorted(KNOWN_BAD, key=len, reverse=True)),
                        re.IGNORECASE)

_IDENT_MAX = 80          # identifiers are short; longer strings are prose → substring rule only

# v4 program and thread names that state the fault (all 422 v4 indexes, 02-12-2026)
V4_NAMES = [
    "cpustarve_c", "cpustarve_go", "crashloop_c", "crashloop_go", "dbdeadlock_c", "deadlock_c", "deadlock_go",
    "fsync_c", "fsync_go", "gcpause_go", "iostall_c", "iostall_go", "lockcont_c", "lockcont_go",
    "prioinv_c", "prioinv_go", "slowcons_c", "slowcons_go",
    "dl_worker", "dl_wrong_order", "sc_consumer", "mid1", "mid2",
]
V4_ROLE_WORDS = ["high", "low"]            # priority-inversion thread names; masked only as names
_V4_WORD = re.compile(r"(?<![\w.-])(" + "|".join(re.escape(n) for n in sorted(V4_NAMES, key=len, reverse=True))
                      + r")(?![\w.-])")
# v4 injector helper files (10-12-2026): their names state the fault (v4_inode_filler.pid, v4_dirty_saved, 
# v4_portscan.pid ...) and a traced shell opens them, so they reach the agent through openat. Each becomes an
# alias of the same "container-xxxxxx" kind; the mount points of the small test file systems too.
_V4_PATH = re.compile(r"/dev/shm/v4_[\w.]+|/mnt/v4[a-z]+|/var/tmp/v4[\w.]*")
_V4_FIELD = re.compile(r'\b((?:prev_|next_|parent_|child_)?comm|procname) = "(' + "|".join(V4_ROLE_WORDS) + r')"')
_NAME_KEYS = {"procname", "comm", "prev_comm", "next_comm", "name", "process", "thread", "thread_name"}


def alias_run(run_id: str) -> str:
    """Opaque, deterministic incident alias shown to the model instead of the run id."""
    return "incident-" + hashlib.sha256(run_id.encode()).hexdigest()[:8]


class Guard:
    """Per-diagnosis pseudonymizer. mask_obj() walks a tool result; unmask() reverses the
    agent's answer (and evidence text) back to real names for scoring/reporting."""

    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self._fwd: dict[str, str] = {}
        self._rev: dict[str, str] = {}
        self._hide: list[tuple[str, str]] = []

    def hide(self, real: str, shown: str):
        """A string the model must never see, replaced everywhere (also inside paths and prose) by `shown`.
        Added 02-12-2026: blueprint tool results echo their expanded command, so the run folder, the trace
        folder and the work folder - all of which hold the run id, and since the 30-11 layout the problem
        name - reached the model in every call. Registered by agent_v2 for each run: $RUN, $TRACE, $WORK and
        the run id -> its incident alias. Applied even when name masking is off: a path is never evidence."""
        if real and len(real) >= 4 and (real, shown) not in self._hide:
            self._hide.append((real, shown))
            self._hide.sort(key=lambda kv: -len(kv[0]))          # the longest first: a path before its run id

    @staticmethod
    def _canon(name: str) -> str:
        """Canonical class for aliasing. The modalities use DIFFERENT names for the injected
        workload (kernel L1 says 'aggressor', metrics says 'anomaly-cpu-stress'): hashing raw
        names would fragment one entity into several pseudonyms and destroy cross-tool identity
        — information the unmasked names did carry. There is at most one injected workload per
        run, so the whole vocab class shares one alias; toxiproxy (a permanent proxy, present in
        normal runs too) is a distinct entity and keeps its own."""
        return "__proxy__" if "toxiproxy" in name.lower() else "__external_workload__"

    def _alias(self, name: str) -> str:
        if name in V4_NAMES or name in V4_ROLE_WORDS:   # one alias per program/thread name, not merged
            if name not in self._fwd:
                a = "program-" + hashlib.sha1(name.encode()).hexdigest()[:6]
                self._fwd[name] = a
                self._rev.setdefault(a, name)
            return self._fwd[name]
        if name not in self._fwd:
            canon = self._canon(name)
            a = "container-" + hashlib.sha1(canon.encode()).hexdigest()[:6]
            self._fwd[name] = a
            self._rev.setdefault(a, name)      # first-seen real name of the class, for unmask
        return self._fwd[name]

    def _mask_str(self, s: str, key: str = "") -> str:
        if len(s) <= _IDENT_MAX and (_VOCAB.match(s) or s.lower() in KNOWN_BAD):
            return self._alias(s)
        if s in V4_ROLE_WORDS and key.lower() in _NAME_KEYS:
            return self._alias(s)
        s = _V4_PATH.sub(lambda m: self._alias(m.group(0)), s)
        s = _V4_WORD.sub(lambda m: self._alias(m.group(1)), s)
        s = _V4_FIELD.sub(lambda m: '%s = "%s"' % (m.group(1), self._alias(m.group(2))), s)
        return _KNOWN_SUB.sub(lambda m: self._alias(m.group(0).lower()), s)

    def _unhide(self, o):
        if isinstance(o, str):
            for real, shown in self._hide:
                if real in o:
                    o = o.replace(real, shown)
            return o
        if isinstance(o, dict):
            return {self._unhide(k): self._unhide(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [self._unhide(x) for x in o]
        return o

    def mask_obj(self, o):
        """Recursively pseudonymize identifiers in a tool result (dict keys + string values)."""
        if self._hide:
            o = self._unhide(o)
        if not self.enabled:
            return o
        if isinstance(o, str):
            return self._mask_str(o)
        if isinstance(o, dict):
            return {(self._mask_str(k) if isinstance(k, str) else k):
                    (self._mask_str(v, k if isinstance(k, str) else "") if isinstance(v, str) else self.mask_obj(v))
                    for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [self.mask_obj(x) for x in o]
        return o

    def unmask(self, name):
        """Alias → real name (identity for anything we never masked)."""
        if not isinstance(name, str):
            return name
        return self._rev.get(name, name)

    def unmask_text(self, text):
        """Replace every alias occurring inside free text (e.g. the evidence sentence)."""
        if not isinstance(text, str) or not self._rev:
            return text
        for a, real in self._rev.items():
            text = text.replace(a, real)
        return text

    def mapping(self) -> dict:
        return dict(self._fwd)


if __name__ == "__main__":
    g = Guard()
    line = ('[10:00:00.1] (+0.0) h sched_switch: { cpu_id = 1 }, { pid = 7, tid = 9, procname = "deadlock_c" }, '
            '{ prev_comm = "low", prev_tid = 9, next_comm = "dl_wrong_order", next_tid = 10 }')
    out = g.mask_obj(line)
    for leak in ("deadlock_c", "dl_wrong_order", '"low"'):
        assert leak not in out, (leak, out)
    assert "program-" in out and "sched_switch" in out and "cpu_id" in out, out
    prose = "idle is low, load is high; deadlock_c (pid 7) waits; mid1 runs; a fsync_go-like name stays: fsync_gox"
    m = g.mask_obj(prose)
    assert "idle is low, load is high" in m and "deadlock_c" not in m and "mid1" not in m and "fsync_gox" in m, m
    r = g.mask_obj({"procname": "high", "confidence": "high", "rows": [{"comm": "low"}], "note": "toxiproxy up"})
    assert r["procname"].startswith("program-") and r["confidence"] == "high", r
    assert r["rows"][0]["comm"].startswith("program-") and "toxiproxy" not in r["note"], r
    a = g.mask_obj("deadlock_c")
    assert a == g.mask_obj("deadlock_c") != g.mask_obj("crashloop_go"), a     # stable, one alias per name
    assert g.unmask(a) == "deadlock_c" and g.unmask_text("culprit %s (pid 7)" % a) == "culprit deadlock_c (pid 7)"
    h = Guard()
    run = "/scratch/x/dataset/runs/F_code/deadlock/controlled/deadlock__controlled-c__default__fault__r1"
    h.hide(run + "/kernel/kernel", "$TRACE"); h.hide(run, "$RUN")
    h.hide("/scratch/x/bp_eval/work/deadlock__controlled-c__default__fault__r1", "$WORK")
    h.hide("deadlock__controlled-c__default__fault__r1", alias_run("deadlock__controlled-c__default__fault__r1"))
    res = h.mask_obj({"cmd": ["extract_slice.sh", run + "/kernel/kernel", "2026-11-28", "10",
                              "/scratch/x/bp_eval/work/deadlock__controlled-c__default__fault__r1/s.txt"],
                      "stdout": "wrote /scratch/x/bp_eval/work/deadlock__controlled-c__default__fault__r1/s.txt from " + run})
    flat = str(res)
    assert "deadlock" not in flat and "dataset/runs" not in flat and "$TRACE" in flat and "$WORK/s.txt" in flat, flat
    off = Guard(enabled=False); off.hide(run, "$RUN")
    assert off.mask_obj("at " + run) == "at $RUN"                   # paths are hidden even with masking off
    print("leakguard self-check OK")
