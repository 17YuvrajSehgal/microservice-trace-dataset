#!/usr/bin/env python3
"""Agent v2: a LangGraph plan / work / review / synthesise loop over the kernel trace.

WHAT CHANGED FROM v1 (agent.py), and why each one is here rather than being a nice idea:

  1. run_python (codetool.py). v1 could only ask the questions its six tools expressed. The
     three problems it failed hardest on need aggregations none of them can state: summed
     sched_stat_runtime per container (svc_cpu_cap), a retransmission rate over a window
     (anomaly_net), per-flow grouping (svc_net). Now it writes the aggregation itself.
  2. A SCRATCHPAD. Workers record findings as structured claims. v1 carried everything in one
     message thread and a long investigation lost what it found early.
  3. PLANNER AND WORKERS. One planner splits the investigation, several workers run in
     parallel on their own message threads, a reviewer decides whether to go again. v1 did
     everything in one thread, which made it cheap to stop early.

WHAT DELIBERATELY DID NOT CHANGE, because the study depends on it:

  - the prompt body, the fault vocabulary and the submit_diagnosis contract live in utils.py
    (extracted verbatim from v1), so v2 answers the same question in the same words.
  - leakguard masks every tool result, including anything run_python prints.
  - transcript.py records every prompt, every raw API response, every tool result and every
    code snippet. LangGraph orchestrates; it never owns the prompt. That is the whole reason
    the model calls go through config.make_client() and not through a LangChain chat wrapper -
    the audit record is the paper's evidence and must not depend on a library's message
    translation.
  - NOTHING HERE READS ground_truth.json.

The agent needs only a RUN DIRECTORY (the folder that holds the kernel trace); there is no
data-layer dependency. diagnose(run_dir) / Chat(run_dir) take the path directly.
"""
from __future__ import annotations
import json, operator, os, re, sys, threading, time
from types import SimpleNamespace
from typing import Annotated, Any, TypedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
import codetool
import blueprints
import logtool
import leakguard
import transcript as T
from utils import (KERNEL_ONLY_TOOLS, SENT_CAP, SENT_CAP_BY_TOOL, SAFE_PAGING, ABL_FLAT_CAP,
                   api_call, checked, fit_result, page_result, run_tool, tool_defs,
                   unmask_diagnosis, add_paging, KO_HEAD, FAULT_VOCAB, KO_RULES)

# the chat-only code tools return file text; give them the room ctf_lines gets
SENT_CAP_BY_TOOL.update({"code_read": 18000, "code_grep": 14000, "code_tree": 14000,
                         # a blueprint script's stdout (a budget table, a rhythm chart)
                         "blueprint_tool": 30000})

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

# Set to abort an in-flight run. Checked before every model call, which is the only place a
# run spends real time, so a cancel lands within one API round trip rather than at the end of
# the graph. Cleared by diagnose() on entry, so a previous cancel cannot kill the next run.
CANCEL = threading.Event()


class Cancelled(RuntimeError):
    pass


MAX_ROUNDS = 2          # planner rounds; a second one only if the reviewer asks
# Raised from 12 after measuring 554 workers. The distribution of steps used was roughly
# flat from 7 to 11 (53, 48, 46, 54, 42 workers) and then spiked to 280 at exactly 12 -
# that is a wall, not a natural stopping point. 51% of workers were hitting it.
#
# This costs nothing for the half that conclude early: a worker that is done stops, and
# never touches the extra room. It is only spent by the workers that were being cut off,
# and those recorded a median of 1 finding against 2 for workers that finished.
#
# Affordable because the context window is nowhere near full - the worst single call in
# 120 runs used 63k of 400k tokens, 15.7%.
#
# Raised again, 20 Oct, from 18 to 40, because of safe paging (utils.page_result). 18 was
# sized for a world where a tool answered once and that was final - there was nothing more
# to ask for, so nothing to spend extra steps on. Now there is: recovering the paper's own
# worst real case (a result the old flat cut dropped entirely) took 8 pages - 8 steps - for
# ONE field of ONE call. An investigation can easily touch two or three results that large.
# 40 covers that (roughly 10 steps of normal exploration, as the historical median already
# was, plus two such recoveries, plus room to spare) without being open-ended. The
# out-of-steps fallback below still fires if even that is not enough, so nothing is lost
# silently either way.
MAX_WORKER_STEPS = int(os.environ.get("ABL_WORKER_STEPS", "40"))   # tool-calling turns inside one worker; 12 was the old measured wall, 18 the pre-paging ceiling
MAX_SUBTASKS = 4
# S4 ablation: drop the automatic computed-evidence channel to the synthesiser.
ABL_NO_COMPUTED = os.environ.get("ABL_NO_COMPUTED", "0") == "1"


# --------------------------------------------------------------------------------------
# State
# --------------------------------------------------------------------------------------
class S(TypedDict, total=False):
    run_id: str
    shown_id: str
    plan: list
    findings: Annotated[list, operator.add]   # the scratchpad; workers append concurrently
    # What the workers COMPUTED, as opposed to what they chose to claim. Captured
    # automatically from every run_python call so that a result cannot be lost by a worker
    # moving on without writing it down - which is exactly how the dependency_outage answer
    # was lost on 29-09.
    computed: Annotated[list, operator.add]
    round: int
    again: list
    diagnosis: dict | None
    worker_stats: Annotated[list, operator.add]


# --------------------------------------------------------------------------------------
# Prompts.
#
# The investigation METHOD is v1's, word for word - that is deliberate, so v1 and v2 differ in
# capability rather than in advice. But v1's opening paragraph counts the tools, and a prompt
# that miscounts them is not a cosmetic problem. The first v2 smoke run proves it: run_python
# was in the schema for every worker, the planner wrote four subtasks phrased entirely in terms
# of the six older tools, and the agent never once wrote code. The prompt said "six tools" and
# the model believed the prompt over the schema.
#
# So the head is patched in exactly two places - the count, and the enumeration - and the
# capability is introduced after the METHOD rather than inside it, leaving v1's numbered steps
# byte-identical. The asserts fail loudly if that wording ever drifts, because a silent miss
# here reads as "the agent chose not to write code" when it was actually told it could not.
_OLD_COUNT = "through six tools."
_OLD_LAST = ("One shows the raw record: ctf_lines "
             "(real event lines with all their fields, over a narrow range).")
assert _OLD_COUNT in KO_HEAD and _OLD_LAST in KO_HEAD, "v1 prompt wording changed"

_V2_HEAD = KO_HEAD.replace(
    _OLD_COUNT, "through seven tools.").replace(
    _OLD_LAST, _OLD_LAST + " And one computes whatever the other six cannot express: "
    "run_python, which runs Python you write over the WHOLE recording, already loaded as a "
    "pandas DataFrame.")

_V2_CODE = (
    "WRITING CODE. The six fixed tools answer a fixed set of questions. run_python answers the "
    "rest, and several things you will want are only reachable that way:\n"
    "- totals per container over a range - summed sched_stat_runtime is CPU time actually "
    "consumed, which no count of events gives you\n"
    "- rates and ratios, including one series against another, and before against after\n"
    "- anything needing a field parsed out of the raw line: TCP source_port/dest_port/seq, "
    "block sectors, scheduling priorities\n"
    "- correlating two events across every 100 ms bucket at once, rather than eyeballing a "
    "30-bucket chart\n"
    "Reach for it whenever a question is about a QUANTITY rather than a shape. If a check you "
    "need requires a number the fixed tools cannot produce, compute it - do not abandon the "
    "check and do not report a figure you did not measure.\n"
    "\n")

# Why this exists: measured on this exact project, a worker was handed a result with the
# deciding number in it, saw only part of it, and reported "nothing found" - three separate
# times, on three different faults. Paging removes the EXCUSE (nothing is silently cut any
# more) but not the RISK (a worker can still stop reading early). This block closes that gap
# in the prompt, not just in the tool.
_V2_PAGING = (
    "READING A RESULT THAT DOES NOT FIT IN ONE REPLY. Any tool can hand you back PART of an "
    "answer, plus a `_page` field saying exactly what is missing and how to see it, for "
    "example:\n"
    '  "_page": {"page": 1, "note": "More data remains: {\'present_throughout\': 98}. Call '
    "this SAME tool with the SAME other arguments and page: 2 to continue.\"}\n"
    "Do that: call the identical tool with the identical other arguments, adding page: 2, "
    "then 3, and so on, until a reply says you have now seen everything. This is free - you "
    "are reading more of an answer already computed, not re-running the query.\n"
    "\n"
    "NEVER conclude something is absent, unknown, or normal from a PARTIAL page if the part "
    "you have not read yet could hold it. Page through to the end first, or narrow the "
    "question (a smaller time window, a procname filter) so the whole answer fits at once. "
    "The one time it is fine to stop early: what you came for is already in hand, and the "
    "remaining pages are a field you were not asking about.\n"
    "\n")

# --------------------------------------------------------------------------------------
# Blueprint-only mode: the agent gets NOTHING but the blueprint's own scripts (via
# blueprint_tool) and note_finding. No index tools, no run_python. This tests whether the
# blueprint's toolkit is sufficient on its own. The prompt head must describe exactly that
# toolset - the first v2 smoke run proved the model believes the prompt over the schema.
# A blueprint is a SEQUENTIAL procedure, so this mode skips the planner fan-out and hands
# ONE worker the steps in order.
_BP_HEAD = (
    "You are a senior SRE handed ONE raw kernel trace from a microservice host. Nobody has "
    "told you whether anything went wrong, when, or where. There is no alert, no known "
    "incident window, and no pre-computed baseline. Finding all of that is the job.\n"
    "\n"
    "YOUR ONLY EVIDENCE is the LTTng kernel trace, and YOUR ONLY INSTRUMENT is "
    "blueprint_tool, which runs the investigation blueprint's own scripts with the exact "
    "command lines the blueprint shows. $TRACE, $WORK and $DUMP in the arguments are "
    "expanded to this run's trace folder, a scratch folder, and the decoded trace text. "
    "You may call several scripts in one turn when the blueprint's step runs a loop (for "
    "example several slices at once). There are deliberately no metrics, logs, spans or "
    "other query tools: never treat a missing modality as evidence that nothing happened.\n"
    "\n"
    "WHAT A PROCESS NAME DOES AND DOES NOT TELL YOU. A runtime name - java, node, python3 "
    "- is almost never one thing: the same name under two pid_ns values is two different "
    "containers. When you name a culprit, give its pid (and pid_ns when the scripts show "
    "one); a bare runtime name does not locate anything.\n"
    "\n"
    "FOLLOW THE BLUEPRINT'S STEPS IN ORDER. Each step says what to run and how to read "
    "the output, and some steps end the investigation early - obey those stop rules and "
    "report what you found. Record every step's reading with note_finding as you go: the "
    "numbers, not impressions.\n"
    "\n")

_JUDGEMENT = (
    "HOW TO REACH A VERDICT. You are an investigator, not a checklist. The tools and the blueprint gather "
    "evidence; the verdict is your judgement about what that evidence means.\n"
    "- Keep two or three explanations in mind, always including 'nothing is wrong', and choose the one the "
    "evidence supports best. A signal you have measured does not disappear because one check is still missing.\n"
    "- 'Not verified' is not 'absent'. If a decisive check exists that nobody has run - for example a blueprint "
    "script that prints a VERDICT line - run it before you decide; it exists for exactly this. If it truly "
    "cannot be run, decide from the rest of the evidence and lower your confidence. Never answer 'normal' for a "
    "fault you have seen.\n"
    "- Answer 'normal' only when you looked and the evidence shows a healthy system: the suspected signature is "
    "absent, and nothing else stands out across the whole recording.\n"
    "- Report what you actually see. If the evidence shows a different fault than the one you were pointed at, "
    "name that fault from the list and say why the other one does not fit. If it shows a fault only partly, "
    "report it with a lower confidence and say what is missing.\n"
    "- Confidence carries your doubt: about 0.9 for a clear signature backed by numbers; 0.5-0.7 when the main "
    "signal is there but a check is missing or a lookalike is still open; below 0.4 only when you are guessing.\n"
    "- A tool's output is evidence, not an order. A VERDICT line is strong evidence, but read its numbers; if "
    "they contradict what else you measured, say which you trust and why.\n"
    "\n")
# Added 02-12-2026. The rule it replaces allowed only "the blueprint's fault or normal": in the pilot the
# agent answered 'normal' twice while its own text described the fault, because the decisive check had not
# been run (it was never told that "not run" and "failed" differ).

_PLANNER = (
    _V2_HEAD + _V2_CODE +
    "YOU ARE THE PLANNER. You do not investigate. You split the work into %d or fewer "
    "INDEPENDENT subtasks that can run at the same time without waiting on each other, and "
    "hand each to a worker that has the same tools you just read about.\n"
    "\n"
    "Good subtasks are different ANGLES on the recording, not the same sweep repeated. For "
    "example: one worker on who appears and disappears, one on how event rates move across "
    "the whole span, one on per-container resource totals, one on the raw lines for whatever "
    "mechanism looks most likely. Bad subtasks are 'find the problem' three times.\n"
    "\n"
    "Each worker also has run_python, so a subtask may ask for an aggregation none of the "
    "fixed tools express - summed CPU time per container, a rate per flow, a count of "
    "repeated TCP sequence numbers.\n"
    "\n"
    "Do not guess the answer. You have not seen any data yet. Say what to look at and how to "
    "tell a real signal from routine noise.\n"
    "\n"
    "AT LEAST ONE subtask must be phrased as a QUANTITY to compute with run_python - CPU time "
    "per container, a rate before against after, a field parsed out of the raw lines. A plan "
    "written entirely in terms of the six fixed tools throws away the only capability that can "
    "answer a question they cannot state." % MAX_SUBTASKS
)

_WORKER = (
    _V2_HEAD + FAULT_VOCAB + _V2_CODE + _V2_PAGING + _JUDGEMENT +
    "YOU ARE ONE WORKER of several, each given a different part of the same investigation. "
    "Do YOUR part properly rather than rushing to a verdict - another worker is covering the "
    "angle you were not given, and a reviewer will put the pieces together.\n"
    "\n"
    "Record what you find with note_finding, as you find it. A finding is a specific claim "
    "with the numbers behind it: which container, which time range, what changed and by how "
    "much. 'Something looks odd around 13:12' is not a finding. Record what you RULED OUT "
    "too - a checked-and-clean angle stops the reviewer chasing it.\n"
    "\n"
    "run_python is there for anything the fixed tools cannot express. Prefer it over guessing "
    "from counts. Print summaries, not raw rows.\n"
    "\n"
    "When your part is done, stop calling tools and reply with one short paragraph. Do not "
    "call submit_diagnosis - that is the synthesiser's job, not yours.\n"
)

_BP_WORKER = (
    _BP_HEAD + FAULT_VOCAB + _V2_PAGING + _JUDGEMENT +
    "YOU ARE THE INVESTIGATOR. Work the blueprint start to finish. Record what you find "
    "with note_finding as you find it - a finding is a specific claim with the numbers "
    "behind it: which process, which time range, what changed and by how much. Record what "
    "you RULED OUT too. When the blueprint's steps are done (or a stop rule fires), stop "
    "calling tools and reply with one short paragraph. Do not call submit_diagnosis - that "
    "is the synthesiser's job, not yours.\n")

_BP_SYNTH = (
    _BP_HEAD + FAULT_VOCAB + KO_RULES + "\n\n" + _JUDGEMENT +
    "YOU ARE THE SYNTHESISER. The investigation is finished. Below is everything the "
    "investigator recorded. Weigh it, resolve disagreements by which claim carries the "
    "stronger numbers, and commit with submit_diagnosis.\n"
    "\n"
    "You did not run the tools yourself, so do not invent evidence that is not in the "
    "notes. If the notes do not support a time range, say 'unknown' for the window rather "
    "than guessing one. An honest low-confidence answer counts; a confident invented one "
    "does not.\n")

_REVIEWER = (
    "You are reviewing an incident investigation of a kernel trace. Several workers each "
    "covered a different angle and recorded what they found. Your job is to decide whether "
    "the evidence already identifies WHAT went wrong, WHERE and WHEN, or whether one more "
    "round of targeted work would settle it.\n"
    "\n"
    "Ask for another round only if a SPECIFIC question would change the answer, and say what "
    "that question is. Do not ask for another round merely because the evidence is thin - if "
    "the trace does not support a confident answer, that is itself the finding. At most one "
    "further round is available, so spend it on the one thing that matters most.\n"
    "If the workers saw a fault signature but nobody ran the decisive check for it (for example a blueprint "
    "script that prints a VERDICT line), that IS the question worth another round: ask for exactly that check.\n"
)

_SYNTH = (
    _V2_HEAD + FAULT_VOCAB + KO_RULES + "\n\n" + _JUDGEMENT +
    "YOU ARE THE SYNTHESISER. The investigation is finished. Below is everything the workers "
    "recorded. Weigh it, resolve disagreements by which claim carries the stronger numbers, "
    "and commit with submit_diagnosis.\n"
    "\n"
    "You did not run the tools yourself, so do not invent evidence that is not in the notes. "
    "If the notes do not support a time range, say 'unknown' for the window rather than "
    "guessing one. An honest low-confidence answer counts; a confident invented one does not.\n"
)

_NOTE_DEF = {
    "name": "note_finding",
    "description": ("Record one finding in the shared scratchpad. Call it as soon as you have "
                    "something specific, not at the end. Findings are the only thing that "
                    "survives to the synthesiser - anything you leave in your own reasoning "
                    "is lost."),
    "parameters": {"type": "object", "properties": {
        "claim": {"type": "string", "description":
                  "what you found, in one or two plain sentences, with the numbers"},
        "where": {"type": "string", "description":
                  "the process, pid_ns/container or 'host' it concerns, or 'unclear'"},
        "when": {"type": "string", "description":
                 "the time range it concerns as HH:MM:SS - HH:MM:SS, or 'whole recording'"},
        "evidence": {"type": "string", "description":
                     "which tool call or snippet, and the decisive numbers"},
        "ruled_out": {"type": "boolean", "description":
                      "true if this records something you CHECKED AND CLEARED"},
        "confidence": {"type": "number", "description": "0..1"}},
        "required": ["claim", "where", "evidence", "confidence"]},
}

_PLAN_DEF = {
    "name": "submit_plan",
    "description": "Hand the subtasks to the workers.",
    "parameters": {"type": "object", "properties": {
        "subtasks": {"type": "array", "maxItems": MAX_SUBTASKS, "items": {
            "type": "object", "properties": {
                "title": {"type": "string", "description": "3-6 words"},
                "instruction": {"type": "string", "description":
                                "what this worker should do, concretely, and what would count "
                                "as a real signal rather than routine noise"}},
            "required": ["title", "instruction"]}}},
        "required": ["subtasks"]},
}

_REVIEW_DEF = {
    "name": "submit_review",
    "description": "Decide whether one more round of work is needed.",
    "parameters": {"type": "object", "properties": {
        "enough": {"type": "boolean", "description":
                   "true if the evidence already answers what, where and when"},
        "gaps": {"type": "string", "description": "what is still open, in one or two sentences"},
        "followups": {"type": "array", "maxItems": 2, "items": {
            "type": "object", "properties": {
                "title": {"type": "string"},
                "instruction": {"type": "string"}},
            "required": ["title", "instruction"]},
            "description": "only if enough is false"}},
        "required": ["enough", "gaps"]},
}


# --------------------------------------------------------------------------------------
# Run-scoped services. One sandbox per run, shared under a lock: loading a 3-million-row
# index takes seconds, and workers run concurrently but each sandbox call is one
# request/response over a pipe, so serialising the calls is both necessary and cheap.
# --------------------------------------------------------------------------------------
class Ctx:
    def __init__(self, run_dir, guard, tr, run_id, index_root=None):
        self.run_dir, self.guard, self.tr, self.run_id = run_dir, guard, tr, run_id
        self.repo = None                      # a connected code repo (Chat, or diagnose code_root)
        self.logs = None                      # logtool.LogTools when the logs modality is on
        self.orientation = ""     # the recording's timespan, computed once, given to all workers
        self.bp = None                        # blueprints.Runner when a blueprint is given
        self.bp_def = None                    # the blueprint_tool schema for this run
        self.bp_only = False                  # blueprint-only mode: no index tools/run_python
        self.sb = codetool.Sandbox(run_id, index_root=index_root)
        self.sb_lock = threading.Lock()
        self.tr_lock = threading.Lock()
        self.bytes = 0
        self.tok_in = 0
        self.tok_out = 0
        self.snippets = []
        self.computed = []
        self.page_cache = {}                  # (tool, other-args) -> paging state; see _exec_tool
        self.page_lock = threading.Lock()

    def event(self, kind, **kw):
        with self.tr_lock:
            self.tr.event(kind, **kw)

    def add_tokens(self, r):
        u = getattr(r, "usage", None)
        with self.tr_lock:
            self.tok_in += getattr(u, "prompt_tokens", 0) or 0
            self.tok_out += getattr(u, "completion_tokens", 0) or 0


CTX: Ctx | None = None      # set by diagnose(); the graph nodes read it


def _to_anthropic_messages(messages):
    """Translate the OpenAI chat-completions message list this whole file is written in terms
    of into Anthropic's shape, so only this one function needs to know the difference. Merges
    consecutive tool-result turns into one user message with several tool_result blocks - the
    API accepts them separate, but splitting them trains the model to stop making parallel
    tool calls (see the Claude API tool-use docs)."""
    system, amsgs = "", []
    for m in messages:
        role = m["role"]
        if role == "system":
            system = (system + "\n\n" + m["content"]) if system else m["content"]
        elif role == "tool":
            block = {"type": "tool_result", "tool_use_id": m["tool_call_id"], "content": m["content"]}
            if amsgs and amsgs[-1]["role"] == "user" and isinstance(amsgs[-1]["content"], list) \
               and amsgs[-1]["content"][0].get("type") == "tool_result":
                amsgs[-1]["content"].append(block)
            else:
                amsgs.append({"role": "user", "content": [block]})
        elif role == "assistant":
            blocks = []
            if m.get("content"):
                blocks.append({"type": "text", "text": m["content"]})
            for c in m.get("tool_calls") or []:
                blocks.append({"type": "tool_use", "id": c["id"], "name": c["function"]["name"],
                               "input": json.loads(c["function"]["arguments"] or "{}")})
            amsgs.append({"role": "assistant", "content": blocks or " "})
        else:
            amsgs.append({"role": "user", "content": m["content"]})
    return system, amsgs


class _CompatResponse:
    """Normalizes a native anthropic.types.Message into the OpenAI ChatCompletion shape every
    caller in this file expects (.choices[0].message.content/.tool_calls, .usage.*), so _call()
    is the only place that knows Claude isn't OpenAI-compatible. model_dump() delegates to the
    real response so the transcript (T.to_jsonable) still records it with full fidelity."""
    def __init__(self, raw):
        text = "".join(b.text for b in raw.content if b.type == "text")
        tool_calls = [SimpleNamespace(id=b.id, type="function",
                                      function=SimpleNamespace(name=b.name, arguments=json.dumps(b.input)))
                      for b in raw.content if b.type == "tool_use"]
        self.choices = [SimpleNamespace(message=SimpleNamespace(content=text, tool_calls=tool_calls))]
        self.usage = SimpleNamespace(prompt_tokens=raw.usage.input_tokens,
                                     completion_tokens=raw.usage.output_tokens)
        self._raw = raw

    def model_dump(self):
        return self._raw.model_dump()


def _anthropic_call(client, messages, tools, force):
    system, amsgs = _to_anthropic_messages(messages)
    kw = {}
    atools = [{"name": t["name"], "description": t.get("description", ""),
              "input_schema": t["parameters"]} for t in tools]
    if atools:
        kw["tools"] = atools          # tools=[] is rejected by some providers; omit instead
    if force:
        kw["tool_choice"] = {"type": "tool", "name": force}
    # No temperature: Opus 4.6+ / Sonnet 5 / Fable 5 reject any non-default sampling param with
    # a 400 (shared/model-migration.md), and this harness's reproducibility knob (RCA_TEMPERATURE)
    # was never meaningful for Claude's deterministic-by-default behavior anyway.
    return _CompatResponse(client.messages.create(
        model=config.model_id(), max_tokens=config.MAX_TOKENS,
        system=system, messages=amsgs, **kw))


# Local-model compatibility, OFF by default (RCA_LOCAL_COMPAT=1 to enable). A small local
# backend (e.g. Qwen on LM Studio) may not emit OpenAI structured tool_calls - it writes the
# call as text - and may reject the forced-object tool_choice. When this is on, _call uses
# tool_choice="required" instead of the object form and parses a tool call out of the text when
# the SDK gives back no tool_calls. When off, the cloud path is byte-for-byte unchanged.
LOCAL_COMPAT = os.environ.get("RCA_LOCAL_COMPAT", "0") == "1"


def _coerce_tool_calls(m):
    """When a backend returns tool calls as text, build the tool_calls the agent expects.

    Recognises ```json {...}``` fences, <tool_call>...</tool_call> wrappers, and a bare JSON
    object, each shaped {"name": ..., "arguments": {...}}. Returns the message unchanged when it
    already has tool_calls or nothing parseable is found."""
    if getattr(m, "tool_calls", None):
        return m
    content = m.content or ""
    blobs = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", content, re.S)
    blobs += re.findall(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", content, re.S)
    if not blobs:
        s = content.strip()
        if s.startswith("{") and '"name"' in s:
            blobs = [s]
    calls = []
    for i, b in enumerate(blobs):
        try:
            o = json.loads(b)
        except ValueError:
            continue
        name = o.get("name") or o.get("tool") or o.get("function")
        if not name:
            continue
        args = o.get("arguments", o.get("args", {}))
        args = args if isinstance(args, str) else json.dumps(args)
        calls.append(SimpleNamespace(id="call_%d" % i, type="function",
                                     function=SimpleNamespace(name=name, arguments=args)))
    if not calls:
        return m
    return SimpleNamespace(content=content, tool_calls=calls,
                           role=getattr(m, "role", "assistant"))


def _call(messages, tools, node, step, force=None):
    """One model call. Recorded in the transcript exactly as v1 records it."""
    if CANCEL.is_set():
        raise Cancelled("run cancelled")
    client = config.make_client()
    t0 = time.time()
    if config.sdk_kind() == "anthropic":
        call = lambda: checked(_anthropic_call(client, messages, tools, force))
    else:
        kw = dict(config.openai_create_kwargs())
        schema = [{"type": "function", "function": t} for t in tools]
        if schema:
            kw["tools"] = schema          # tools=[] is rejected by some providers; omit instead
        if force:
            # Cloud: force exactly this function. Local backends reject the object form and only
            # accept none/auto/required - with a single-tool schema, "required" forces it too.
            kw["tool_choice"] = "required" if LOCAL_COMPAT else \
                {"type": "function", "function": {"name": force}}
        call = lambda: checked(client.chat.completions.create(
            model=config.model_id(), messages=messages, **kw))
    # checked() raises when the provider returns 200 with an error body - OpenRouter does that
    # for rate limits - so _api_call's retry can see it. Without it the SDK hands back an object
    # whose .choices is None and the next line dies with a TypeError that says nothing.
    r = api_call(call, CTX.tr, step)
    CTX.event("api_response", node=node, step=step,
              latency_ms=int((time.time() - t0) * 1000), response=T.to_jsonable(r))
    CTX.add_tokens(r)
    m = r.choices[0].message
    return _coerce_tool_calls(m) if LOCAL_COMPAT else m


def _exec_tool(name, args, node, step):
    """Run one tool and return the masked, size-fitted string the model will see.

    Paging (SAFE_PAGING, default on): `page` is read off args and never forwarded to the
    underlying tool - the tool itself has no idea paging exists. On page 1 (or a key never
    seen before) the tool runs for real, exactly as before, and its FULL result is cached.
    Every later page is served from that cache - no re-run, no extra cost, no re-decoding a
    trace just to see the next slice. This is skipped entirely under ABL_FLAT_CAP, which
    exists only to reproduce the v1 defect measured in nier-2027/ - that condition must stay
    exactly what it was when it was measured.
    """
    page = int(args.get("page") or 1) if isinstance(args, dict) else 1
    call_args = {k: v for k, v in (args or {}).items() if k != "page"}

    paging_active = SAFE_PAGING and not ABL_FLAT_CAP and name not in (
        "submit_diagnosis", "note_finding", "submit_plan", "submit_review")
    cache_key = (name, json.dumps(call_args, sort_keys=True, default=str)) if paging_active else None

    cached = CTX.page_cache.get(cache_key) if cache_key else None
    if cached is not None and page > 1:
        res, b = cached["res"], 0          # already counted once, on page 1
    elif name == "run_python":
        with CTX.sb_lock:
            res = CTX.sb.run(call_args.get("code") or "")
        CTX.snippets.append({"node": node, "code": call_args.get("code"),
                             "why": call_args.get("why"), "result": res})
        # Capture it for the synthesiser too. The full snippet is already in the transcript;
        # this is the short version that travels with the run.
        out = (res.get("stdout") or "").strip()
        if out or res.get("error"):
            CTX.computed.append({
                "node": node,
                "why": (call_args.get("why") or "")[:160],
                "output": out[:COMPUTED_OUT_CAP],
                "truncated": len(out) > COMPUTED_OUT_CAP,
                "error": (res.get("error") or "")[:160] or None,
            })
        b = len(json.dumps(res, default=str))
    elif name == "blueprint_tool" and CTX.bp is not None:
        res = CTX.bp.run(call_args.get("script") or "", call_args.get("args") or [])
        b = len(json.dumps(res, default=str))
    elif name in logtool.TOOL_NAMES and CTX.logs is not None:
        res = CTX.logs.call(name, call_args)
        b = len(json.dumps(res, default=str))
    elif name.startswith("code_") and CTX.repo is not None:
        res = CTX.repo.call(name, call_args)
        b = len(json.dumps(res, default=str))
    else:
        res, b = run_tool(CTX.run_dir, name, call_args)
    CTX.bytes += b
    masked = CTX.guard.mask_obj(res)

    if paging_active:
        with CTX.page_lock:
            if cached is None:
                cached = {"res": res, "state": {}}
                CTX.page_cache[cache_key] = cached
            sent, complete = page_result(masked, page, SENT_CAP_BY_TOOL.get(name, SENT_CAP),
                                         cached["state"])
        CTX.event("tool_execution", node=node, step=step, tool=name, arguments=args,
                  result=res, result_bytes=b, sent=sent, page=page, complete=complete,
                  sent_cap=SENT_CAP_BY_TOOL.get(name, SENT_CAP))
        return sent

    cap = SENT_CAP_BY_TOOL.get(name, SENT_CAP)
    sent, cut, dropped = fit_result(masked, cap)
    CTX.event("tool_execution", node=node, step=step, tool=name, arguments=args,
              result=res, result_bytes=b, sent=sent, truncated=cut, dropped=dropped,
              sent_cap=cap)
    return sent


# Chars of tool output kept verbatim in one worker's thread. This one is NOT sized for
# generosity: a thread is re-sent on every step, so its cost grows with the square of the turns,
# and raising it was measured to take a run from 303k tokens to 545k. It is safe to trim here
# precisely because run_python output is captured separately and reaches the synthesiser whole -
# nothing is lost, only re-sent less often. Measured: 0 threads had anything elided in either
# test run at this budget.
# Raised from 80,000. Measured: threads reach 143,632 chars before trimming, so the old
# budget was discarding real content on the longest steps. Trimming only fires on 4% of
# steps, so this changes almost nothing for a typical worker and stops the longest ones
# losing what they gathered. With more steps allowed, threads get longer, so the two
# changes belong together.
THREAD_BUDGET = int(os.environ.get("ABL_THREAD_BUDGET", "150000"))
# How much of each run_python output travels to the synthesiser. Enough for a ranking table -
# the thing that was lost was a 3-row table - without carrying whole dumps.
# Measured: the 1,600 cap cut 25 of 47 computations, and the 24,000 total dropped more than
# half of what the workers produced - 57,852 chars in one run. Both are now set so that a real
# run carries everything. Uncapped the synthesiser prompt reaches about 22k tokens, which is
# 5.5% of the window; these are a backstop against a pathological run, not a routine trim.
COMPUTED_OUT_CAP = int(os.environ.get("ABL_COMPUTED_OUT_CAP", "12000"))   # env-tunable for small local contexts
COMPUTED_TOTAL_CAP = int(os.environ.get("ABL_COMPUTED_TOTAL_CAP", "240000"))  # ~60k tokens; shrink for local


def _trim_thread(msgs, node=None, step=None):
    """Keep the most recent tool output verbatim and stub what came before it.

    A tool-calling thread re-sends everything before it on every step, so cost grows with the
    square of the number of steps. Measured on the first full v2 run: one worker that used all
    12 steps spent 322k of the run's 545k prompt tokens on its own, its per-call thread having
    grown to 44k. A single ctf_proclife result is about 11k tokens and was re-sent nine times.

    Stubbing rather than deleting, because the API requires every tool_call to still have its
    matching tool message. And it is safe to stub precisely because the worker records what
    matters through note_finding as it goes: the scratchpad is what reaches the synthesiser,
    not this thread. The stub names the tool and the step so the model can call it again if it
    genuinely needs the detail back.
    """
    idx = [i for i, m in enumerate(msgs) if m.get("role") == "tool"]
    spent = 0
    keep = set()
    for i in reversed(idx):
        c = msgs[i].get("content") or ""
        if spent + len(c) > THREAD_BUDGET and keep:
            break
        spent += len(c)
        keep.add(i)
    out, elided = [], []
    for i, m in enumerate(msgs):
        if m.get("role") == "tool" and i not in keep and len(m.get("content") or "") > 400:
            elided.append({"index": i, "chars": len(msgs[i]["content"])})
            m = dict(m)
            m["content"] = ("[earlier result elided to keep this thread small - %d characters. "
                            "Your note_finding entries are kept in full. Call the tool again if "
                            "you need the detail back.]" % len(msgs[i]["content"]))
        out.append(m)
    # Record the SHAPE of every step and exactly what trimming removed. The thread itself is not
    # stored - it is reconstructable from api_response plus tool_execution, both of which carry
    # node and step, and storing it per step would be quadratic. What could not be reconstructed
    # is what was dropped, so that is what goes in.
    if CTX is not None:
        CTX.event("thread_step", node=node, step=step,
                  messages=len(msgs), tool_messages=len(idx),
                  chars_sent=sum(len(m.get("content") or "") for m in out
                                 if isinstance(m.get("content"), str)),
                  chars_before_trim=sum(len(m.get("content") or "") for m in msgs
                                        if isinstance(m.get("content"), str)),
                  elided=elided, budget=THREAD_BUDGET)
    return out


def _worker_tools():
    if CTX is not None and CTX.bp_only:
        # blueprint-only: the blueprint's scripts and the scratchpad, nothing else
        return [add_paging(CTX.bp_def), _NOTE_DEF]
    defs = [t for t in tool_defs()
            if t["name"] in KERNEL_ONLY_TOOLS and t["name"] != "submit_diagnosis"]
    defs = defs + [codetool.TOOL_DEF, _NOTE_DEF]
    if CTX is not None and CTX.logs is not None:
        defs = defs + logtool.TOOL_DEFS
        if CTX.repo is not None:
            import coderepo
            defs = defs + coderepo.TOOL_DEFS + [logtool.LOG_TO_CODE_DEF]
    if CTX is not None and CTX.bp_def is not None:
        defs.append(CTX.bp_def)       # the blueprint's own scripts, when a blueprint is given
    return [add_paging(d) for d in defs]


# --------------------------------------------------------------------------------------
# Nodes
# --------------------------------------------------------------------------------------
def n_plan(state: S) -> dict:
    if CTX is not None and CTX.bp_only:
        # A blueprint is a sequential procedure: parallel subtasks would each need the
        # previous step's output. One investigator walks the steps in order; no planner call.
        subs = [{"title": "follow the blueprint",
                 "instruction": ("Work the blueprint's steps in order, start to finish, "
                                 "using blueprint_tool for every command it shows. Obey its "
                                 "stop rules. Record each step's reading with note_finding.")}]
        CTX.event("plan", round=1, subtasks=subs, planner="skipped (blueprint-only)")
        return {"plan": subs, "round": 1}
    msgs = [{"role": "system", "content": _PLANNER},
            {"role": "user", "content":
             "Kernel trace '%s' from one host, one recording. Nobody has told you whether "
             "anything went wrong. Split the investigation and call submit_plan."
             % state["shown_id"]}]
    CTX.event("planner_prompt", text=_PLANNER, user=msgs[1]["content"])
    m = _call(msgs, [_PLAN_DEF], "planner", 0, force="submit_plan")
    subs = []
    if m.tool_calls:
        try:
            subs = (json.loads(m.tool_calls[0].function.arguments or "{}") or {}).get(
                "subtasks") or []
        except Exception:                                               # noqa: BLE001
            subs = []
    if not subs:
        # a planner that returns nothing must not silently become a no-op run
        subs = [{"title": "full investigation",
                 "instruction": "Investigate the whole recording on your own judgement."}]
    subs = subs[:MAX_SUBTASKS]
    if CTX is not None and CTX.bp_def is not None:
        # A blueprint with its own tools was handed over, but the planner does not see it and
        # its generic subtasks never direct anyone to RUN it - measured across three runs,
        # blueprint_tool was called 8, 2 and 0 times, purely on worker whim, and the method's
        # deciding checks mostly never executed. Dedicate one worker to the procedure,
        # deterministically; the other subtasks keep their breadth.
        bp_task = {"title": "execute the blueprint's procedure",
                   "instruction": ("Work the given blueprint's steps IN ORDER with "
                                   "blueprint_tool, start to finish, exactly as its method "
                                   "shows ($TRACE/$WORK/$DUMP are expanded for you). Run its "
                                   "deciding check even when earlier readings look normal, "
                                   "and record each step's reading with note_finding - "
                                   "including checks that come back clean.")}
        subs = (subs[:MAX_SUBTASKS - 1] + [bp_task]) if len(subs) >= MAX_SUBTASKS             else subs + [bp_task]
    if CTX is not None and CTX.logs is not None:
        # Same defect, same fix. The planner's prompt describes the kernel tools only, so its
        # subtasks never send anyone to the logs or the code. Measured on the first logs pilot:
        # 0 log calls on one run, 0 code calls on both, both verdicts wrong.
        ins = ("Start with log_overview, then log_events for the whole recording, then "
               "log_latency. Report, with times: which container's messages or request "
               "latency CHANGED mid-run, when the change began, and which containers stayed "
               "the same. A container that complains is usually a caller of the slow one - "
               "say which is which. Record each reading with note_finding, including 'no "
               "change' ones.")
        if CTX.repo is not None:
            ins += (" Then go to the code: for the method or log line that changed, use "
                    "log_to_code and code_read on its function and the functions it calls, "
                    "and look for what would make it slow under load - a lock held across "
                    "a query or a network call, a query inside a loop, synchronous CPU work "
                    "or a busy wait in a request handler, a list that only grows. Quote "
                    "path:line for anything you find, and say so plainly if the code looks "
                    "clean.")
        log_task = {"title": "logs" + (" and code" if CTX.repo is not None else ""),
                    "instruction": ins}
        # Keep the blueprint worker. This line used to be subs[:MAX_SUBTASKS - 1] + [log_task],
        # and when the planner returned a full plan the blueprint task sat in the last slot
        # and was cut: on normal_none_burst_r1 blueprint_tool was called 0 times.
        keep = [x for x in subs if x.get("title") == "execute the blueprint's procedure"]
        rest = [x for x in subs if x not in keep]
        subs = rest[:MAX_SUBTASKS - 1 - len(keep)] + keep + [log_task]
    CTX.event("plan", round=1, subtasks=subs)
    return {"plan": subs, "round": 1}


def _fan(state: S):
    return [Send("n_work", {"_task": t, "_i": i, "_round": 1})
            for i, t in enumerate(state["plan"])]


def n_work(payload: dict) -> dict:
    task, i, rnd = payload["_task"], payload["_i"], payload["_round"]
    node = "worker%d.%d" % (rnd, i)
    tools = _worker_tools()
    orient = (CTX.orientation + "\n\n") if CTX.orientation else ""
    msgs = [{"role": "system", "content": _WORKER},
            {"role": "user", "content":
             orient +
             "YOUR SUBTASK: %s\n\n%s\n\nRecord findings with note_finding as you go."
             % (task.get("title", "?"), task.get("instruction", ""))}]
    CTX.event("worker_start", node=node, task=task)
    # The planner's and synthesiser's prompts are recorded; a worker's were not, which is where
    # the cost and all the tool use happen. The system prompt is identical across workers but
    # recorded per worker anyway - it differs between the given and none arms, and a reader
    # should not have to know that to trust what they are looking at.
    CTX.event("worker_prompt", node=node, system=msgs[0]["content"], user=msgs[1]["content"],
              tools=[t["name"] for t in tools])
    found, calls = [], 0
    nudged = False
    concluded = False
    for step in range(MAX_WORKER_STEPS):
        m = _call(_trim_thread(msgs, node, step), tools, node, step)
        a = {"role": "assistant", "content": m.content or ""}
        if m.tool_calls:
            a["tool_calls"] = [{"id": c.id, "type": "function",
                                "function": {"name": c.function.name,
                                             "arguments": c.function.arguments}}
                               for c in m.tool_calls]
        msgs.append(a)
        if not m.tool_calls:
            # A worker that recorded nothing has told the synthesiser nothing, and silence
            # reads identically to "checked and found nothing". Ask once.
            if not found and not nudged:
                nudged = True
                CTX.event("worker_nudge", node=node, step=step)
                msgs.append({"role": "user", "content":
                             "You have not recorded a single finding, so nothing you did "
                             "reaches the synthesiser - it cannot see your tool output, only "
                             "what you write with note_finding. Record what you found, AND "
                             "record what you checked and ruled out, with the numbers. If your "
                             "subtask genuinely produced nothing, say that as a finding with "
                             "ruled_out=true rather than leaving it blank."})
                continue
            concluded = True
            break
        for c in m.tool_calls:
            name = c.function.name
            try:
                args = json.loads(c.function.arguments or "{}")
            except Exception:                                           # noqa: BLE001
                args = {}
            if name == "note_finding":
                args["_from"] = node
                found.append(args)
                CTX.event("finding", node=node, step=step, finding=args)
                msgs.append({"role": "tool", "tool_call_id": c.id, "content": "recorded"})
                continue
            calls += 1
            msgs.append({"role": "tool", "tool_call_id": c.id,
                         "content": _exec_tool(name, args, node, step)})
    # MEASURED on the first two campaigns: 234 of 554 workers ran out of steps with tool calls
    # still pending, and 98 of those had recorded NOTHING - a whole investigation that never
    # reached the synthesiser, because only note_finding does. Workers that concluded on their
    # own recorded a median of 2 findings and none recorded zero.
    #
    # Raising MAX_WORKER_STEPS would cost a step on every worker. This costs ONE call, and only
    # on the workers that were about to be dropped silently. Same reasoning as the nudge above:
    # silence from a worker reads identically to "checked and found nothing".
    if not concluded:
        CTX.event("worker_out_of_steps", node=node, findings_so_far=len(found))
        msgs.append({"role": "user", "content":
                     "You are out of steps. Do not call any more query tools - there is no "
                     "turn left to read their output. Record what you have ALREADY seen using "
                     "note_finding, with the numbers you measured. Only note_finding reaches "
                     "the synthesiser; anything you do not record is lost. If you checked "
                     "something and it came to nothing, record that too with ruled_out=true."})
        try:
            m = _call(_trim_thread(msgs, node, MAX_WORKER_STEPS),
                      [t for t in tools if t["name"] == "note_finding"],
                      node, MAX_WORKER_STEPS)
            for c in (m.tool_calls or []):
                if c.function.name != "note_finding":
                    continue
                try:
                    args = json.loads(c.function.arguments or "{}")
                except Exception:                                       # noqa: BLE001
                    continue
                args["_from"] = node
                args["_late"] = True          # recorded in the wrap-up, not during the work
                found.append(args)
                CTX.event("finding", node=node, step=MAX_WORKER_STEPS, finding=args)
        except Exception as e:                                          # noqa: BLE001
            # a failed wrap-up must not lose the findings the worker already has
            CTX.event("worker_wrapup_failed", node=node, error=repr(e)[:200])

    CTX.event("worker_end", node=node, n_findings=len(found), n_tool_calls=calls,
              ran_out_of_steps=not concluded,
              steps_used=step + 1, max_steps=MAX_WORKER_STEPS,
              final_thread_messages=len(msgs),
              final_thread_chars=sum(len(m.get("content") or "") for m in msgs
                                     if isinstance(m.get("content"), str)))
    return {"findings": found,
            "worker_stats": [{"node": node, "tool_calls": calls, "findings": len(found)}]}


def _scratchpad(state: S) -> str:
    out = []
    for f in state.get("findings") or []:
        out.append("- [%s]%s %s\n    where: %s | when: %s\n    evidence: %s (confidence %s)"
                   % (f.get("_from", "?"), " RULED OUT:" if f.get("ruled_out") else "",
                      f.get("claim", ""), f.get("where", "?"), f.get("when", "?"),
                      f.get("evidence", ""), f.get("confidence")))
    return "\n".join(out) or "(the workers recorded nothing)"


def n_review(state: S) -> dict:
    if state.get("round", 1) >= MAX_ROUNDS:
        CTX.event("review", skipped="round budget spent")
        return {"again": []}
    msgs = [{"role": "system", "content": _REVIEWER},
            {"role": "user", "content": "FINDINGS SO FAR:\n\n" + _scratchpad(state)}]
    m = _call(msgs, [_REVIEW_DEF], "reviewer", 0, force="submit_review")
    rev = {}
    if m.tool_calls:
        try:
            rev = json.loads(m.tool_calls[0].function.arguments or "{}") or {}
        except Exception:                                               # noqa: BLE001
            rev = {}
    CTX.event("review", review=rev)
    if rev.get("enough", True):
        return {"again": []}
    return {"again": (rev.get("followups") or [])[:2], "round": state.get("round", 1) + 1}


def _after_review(state: S):
    """Route to the synthesiser, or fan a second round out to fresh workers.

    Returning the STRING "n_work" here was a bug: a plain conditional edge hands the node the
    whole graph state, while n_work expects the per-worker payload that Send carries. Round one
    worked because it arrives through Send; round two crashed with KeyError: '_task', so only
    the cells where the reviewer actually asked for more work failed - 13 of 48, which is
    exactly the kind of partial failure that reads as flakiness rather than a bug.
    """
    again = state.get("again") or []
    if not again:
        return "n_synth"
    # offset the index so round-two workers get their own labels in the transcript
    return [Send("n_work", {"_task": t, "_i": 100 + i, "_round": state.get("round", 2)})
            for i, t in enumerate(again)]


def _computed_block() -> str:
    """What the workers actually computed, newest last, under a total budget.

    The synthesiser has no tools, so anything a worker computed and did not write down used to
    be unreachable. This is the safety net: raw output, not a claim, so the synthesiser can see
    a result even when the worker that produced it drew no conclusion from it - and can notice
    when one worker's claim contradicts another worker's table.
    """
    if ABL_NO_COMPUTED:
        # v1 defect, reintroduced: the automatic transfer channel does not exist, so the
        # synthesiser sees only what a worker chose to write down. Same string it would see
        # if no code had run at all.
        return "(no code was run)"
    if not CTX or not CTX.computed:
        return "(no code was run)"
    out, used = [], 0
    for c in CTX.computed:
        blk = "- [%s] %s\n%s%s" % (
            c["node"], c["why"] or "(no reason given)", c["output"],
            "\n  ...output truncated" if c["truncated"] else "")
        if c["error"]:
            blk += "\n  ERROR: %s" % c["error"]
        if used + len(blk) > COMPUTED_TOTAL_CAP:
            out.append("- ...%d further results omitted for length; they are in the transcript"
                       % (len(CTX.computed) - len(out)))
            break
        out.append(blk)
        used += len(blk)
    return "\n".join(out)


def n_synth(state: S) -> dict:
    defs = [t for t in tool_defs() if t["name"] == "submit_diagnosis"]
    msgs = [{"role": "system", "content": _SYNTH},
            {"role": "user", "content":
             "Kernel trace '%s'.\n\nWHAT THE WORKERS RECORDED:\n\n%s\n\n"
             "WHAT THE WORKERS COMPUTED - raw output from the code they ran. A worker may have "
             "computed something and drawn no conclusion from it, or drawn a conclusion that "
             "another worker's numbers contradict. Read these against the findings above and "
             "trust the numbers over the summary:\n\n%s\n\nCall submit_diagnosis."
             % (state["shown_id"], _scratchpad(state), _computed_block())}]
    CTX.event("synth_prompt", text=_SYNTH, user=msgs[1]["content"])
    dx = None
    for attempt in range(2):
        m = _call(msgs, defs, "synth", attempt, force="submit_diagnosis")
        if m.tool_calls:
            try:
                dx = json.loads(m.tool_calls[0].function.arguments or "{}")
                break
            except Exception:                                           # noqa: BLE001
                pass
        msgs.append({"role": "user", "content":
                     "You did not produce a usable submit_diagnosis call. Do it now."})
    return {"diagnosis": dx}


def build_graph():
    g = StateGraph(S)
    g.add_node("n_plan", n_plan)
    g.add_node("n_work", n_work)
    g.add_node("n_review", n_review)
    g.add_node("n_synth", n_synth)
    g.add_edge(START, "n_plan")
    g.add_conditional_edges("n_plan", _fan, ["n_work"])
    g.add_edge("n_work", "n_review")
    g.add_conditional_edges("n_review", _after_review, ["n_work", "n_synth"])
    g.add_edge("n_synth", END)
    return g.compile()


# --------------------------------------------------------------------------------------
def _host_profile(run_dir):
    """A paragraph for single-namespace hosts, measured from the count index; "" otherwise.

    Measured on five switch/router traces: every event carried pid_ns 0 (or none), and the
    prompts' "one pid_ns is one container" rule sent the agent hunting for containers that do
    not exist - it even read the `container = N` inside an enum value as a cgroup. A
    multi-namespace host (Sock Shop, the agentic runs) gets nothing, so those prompts are
    unchanged. The index says nothing about any fault; this is trace metadata, like the
    timespan."""
    try:
        import gzip
        import ctf_tool as _ct
        p = _ct._index_for(run_dir)
        if not p:
            return ""
        ns, named = set(), False
        with gzip.open(p, "rt", errors="replace") as f:
            for line in f:
                if line.startswith("#"):
                    continue
                c = line.rstrip("\n").split("\t")
                if len(c) < 4:
                    continue
                ns.add(c[3])
                if len(ns) > 1:
                    return ""
                if c[2] not in ("?", ""):
                    named = True
        if not ns:
            return ""
    except Exception:                                                   # noqa: BLE001
        return ""
    return ("\n\nHOST PROFILE (measured from the index; it says nothing about any fault): every "
            "event in this recording carries the same pid_ns"
            + ("" if named else " and no event carries a process name")
            + ". This is a SINGLE-NAMESPACE host - a bare-metal box such as a switch or router "
            "line card - and there are NO containers on it. Do not look for one, do not report "
            "a pid_ns, and never read the `container = N` number inside an enum value such as "
            "prev_state = ( \"TASK_INTERRUPTIBLE\" : container = 1 ) as a container: it is only "
            "the enum's integer. Name culprits and victims as THREADS - 'comm tid N (prio P) on "
            "cpu C' - using the comm that sched_switch prints; put them in culprit_thread and "
            "victim_thread. On such a host the usual faults are scheduling ones: a thread "
            "starved of CPU by a same-priority crowd on its core (cpu_starvation), a thread "
            "stuck inside one long system call such as fork/clone, ioctl or mmap that freezes "
            "the threads depending on it (syscall_stall), interrupt or softirq work piled on "
            "one CPU (irq_imbalance), or a lock held by a thread that cannot run "
            "(priority_inversion).")


# The split of work between the two sources, stated once. The numbers behind it: on INQUEST
# (26,544 issues) the file that PRINTED the error was rarely the file that was fixed, and on
# our own sweeps logs alone never typed a resource fault. So logs say WHEN and WHO COMPLAINED;
# the kernel says WHY.
_LOGS_NOTE = (
    "\n\nCONTAINER LOGS ARE AVAILABLE TOO, through log_overview, log_events and log_search. "
    "They use the same UTC clock as the kernel tools. Use them for what they are good at: "
    "WHEN a symptom began (the first_seen of a 'new' error template, or the bucket where "
    "log_latency's p50 jumps) and WHICH service complained. The service that LOGS an error is often the victim, not the culprit - a "
    "caller prints 'timeout' because something it depends on is slow. So take the onset time "
    "and the complaining service from the logs, then go to the kernel tools for the cause in "
    "that window. An error template that is present from the first second of the recording "
    "is the baseline, not the fault. Quiet logs do not mean a healthy host: many resource "
    "faults print nothing.")
_CODE_NOTE = (
    "\n\nTHE APPLICATION'S SOURCE IS CONNECTED (code_tree, code_grep, code_read, read-only). "
    "log_to_code maps one log line to the statement that printed it and its function. When "
    "the evidence points at application code - a lock held across I/O, a query inside a loop, "
    "a blocked event loop - walk from that statement to its function and callers, and name "
    "the responsible file and function as path:line in what_is_wrong. The trace proves it "
    "happened; the code explains the mechanism. Do not name code the trace does not implicate. "
    "Put the location in culprit_code as 'path:line function'.")


def _hide_paths(guard, run_dir, run_id, shown, runner=None):
    """Register the strings the model must never see (leakguard.Guard.hide): the run folder, the trace and
    work folders of the blueprint runner, and the run id. Every spelling a tool can print: native, forward
    slashes, the WSL form, and a remote run's own path. Added 02-12-2026: blueprint tool results echo their
    expanded command, so these paths - which name the run and, since the 30-11 layout, the problem - reached
    the model in every blueprint call."""
    def variants(p):
        if not p:
            return []
        p = p.split(":", 1)[1] if (":" in p and len(p.split(":", 1)[0]) > 1) else p   # "<host>:/path"
        out = {p, p.rstrip("/\\"), p.replace("\\", "/").rstrip("/")}
        try:
            out.add(os.path.abspath(p))
            out.add(blueprints._wsl_path(os.path.abspath(p)))
        except Exception:                                                     # noqa: BLE001
            pass
        return [x for x in out if x]
    if runner is not None:
        for p in variants(runner.trace_dir):
            guard.hide(p, "$TRACE")
        for p in variants(runner.workdir):
            guard.hide(p, "$WORK")
        for p in variants(runner.run_dir):
            guard.hide(p, "$RUN")
        # a tool's traceback prints its own path, which names the blueprint folder (pilot 02-12-2026)
        for p in variants(runner.tools_dir):
            guard.hide(p, "$TOOLS")
    for p in variants(run_dir):
        guard.hide(p, "$RUN")
    guard.hide(run_id, shown)


def diagnose(run_dir, blueprint=None, blueprint_only=False, transcript_path=None,
             condition=None, meta=None, skills=None, skill_given=False, problem_hint=None,
             index_root=None, logs=None, code_root=None, **_ignored) -> dict:
    """Investigate the kernel trace in run_dir and return the diagnosis + usage stats.

    logs: also give the workers the run's container logs (logtool.py: log_overview,
    log_events, log_search). Default off, or ABL_LOGS=1. code_root: with logs on, connect the
    application's source too (code_tree/grep/read + log_to_code), so a verdict can name a
    file and function. Default off, or ABL_CODE_ROOT=<dir>.

    blueprint: path to a blueprint markdown (e.g. latency/1_svc_cpu_cap/BLUEPRINT.md).
    Giving one does two things at once: the blueprint text is injected as the given skill,
    AND its sibling tools/ scripts become callable through the blueprint_tool - so the agent
    can follow the blueprint's method with the blueprint's own commands.

    blueprint_only: strip the toolset to blueprint_tool + note_finding (no index tools, no
    run_python), skip the planner fan-out, and run one investigator through the blueprint's
    steps in order. Tests whether the blueprint's own toolkit is sufficient."""
    global CTX
    t0 = time.time()
    run_id = os.path.basename(run_dir.rstrip("/"))
    guard = leakguard.Guard(enabled=config.MASK_NAMES)
    shown = leakguard.alias_run(run_id) if config.MASK_NAMES else run_id

    tr = T.Transcript(run_id, method="agent_v2", condition=condition, extra=meta)
    tr.meta.update({"agent": "v2-langgraph", "mask_names": config.MASK_NAMES,
                    "incident_alias": shown, "max_rounds": MAX_ROUNDS,
                    "max_worker_steps": MAX_WORKER_STEPS, "max_subtasks": MAX_SUBTASKS,
                    "sent_cap_chars": SENT_CAP, "sent_cap_by_tool": dict(SENT_CAP_BY_TOOL),
                    "kernel_only": True})
    CANCEL.clear()
    CTX = Ctx(run_dir, guard, tr, run_id, index_root=index_root)
    # One ctf_timespan, shared. Measured: every worker opened with its own identical
    # ctf_timespan call (4-5 per run), and slice tools were then called with guessed dates.
    # The recording's own bounds are trace metadata, not fault information - handing them
    # over removes duplicate orientation calls without telling anyone where to look.
    try:
        import ctf_tool as _ct
        _ts = _ct.ctf_timespan(run_dir)
        if not _ts.get("error"):
            CTX.orientation = ("The recording spans %s to %s UTC (%.1f s). Every range you "
                               "query must sit inside it."
                               % (_ts.get("begin"), _ts.get("end"),
                                  _ts.get("duration_s") or 0))
    except Exception:                                                   # noqa: BLE001
        pass

    if logs is None:
        logs = os.environ.get("ABL_LOGS", "0") == "1"
    code_root = code_root or os.environ.get("ABL_CODE_ROOT") or None
    if logs:
        if code_root:
            import coderepo
            CTX.repo = coderepo.CodeRepo(code_root)
        CTX.logs = logtool.LogTools(run_dir, repo=CTX.repo)
        tr.meta.update({"kernel_only": False, "logs": True,
                        "code_root": bool(code_root)})

    if blueprint:
        sk, bp_tools = blueprints.load(blueprint)
        skills, skill_given = [sk], True
        if bp_tools:
            CTX.bp = blueprints.Runner(bp_tools, run_dir,
                                       workdir=os.path.join(os.getcwd(), "bp_work", run_id))
            CTX.bp_def = blueprints.make_tool_def(bp_tools)
            tr.event("blueprint_tools", dir=bp_tools,
                     scripts=blueprints.list_scripts(bp_tools),
                     trace_dir=CTX.bp.trace_dir, dump=bool(CTX.bp.dump_path()))
        tr.meta["blueprint"] = os.path.abspath(blueprint)
    _hide_paths(guard, run_dir, run_id, shown, CTX.bp)

    if blueprint_only:
        if CTX.bp_def is None:
            raise ValueError("blueprint_only needs a blueprint with a tools/ dir next to it")
        CTX.bp_only = True
    tr.meta["tools_mode"] = "blueprint_only" if CTX.bp_only else "full"

    global _WORKER, _SYNTH
    worker_sys, synth_sys = _WORKER, _SYNTH
    if skills and skill_given:
        if len(skills) != 1:
            raise ValueError("skill_given expects exactly one blueprint, got %d" % len(skills))
        sk = skills[0]
        if CTX.bp_only:
            extra = ("\n\nTHE BLUEPRINT (given to you; it was not inferred from the "
                     "evidence): %s\nFollow its steps in order with blueprint_tool. Still "
                     "read each output critically - if a discriminating check FAILS, say so "
                     "explicitly rather than forcing the blueprint's conclusion onto "
                     "contradicting evidence.\n%s" % (sk.name, sk.body))
        else:
            # A selector lists several labels and commits to the first check that fires; a
            # specialist blueprint confirms one family or says normal. Measured on a selector:
            # fd_pressure printed its FD EXHAUSTION verdict and the answer still came back
            # 'dependency_outage' (not even one of the selector's labels) from a story built
            # with the generic tools. The commit rule has to be in the prompt, not only the text.
            if "select" in os.path.basename(os.path.dirname(os.path.abspath(blueprint))):
                commit = ("Your fault_type is one of the labels this selector lists and nothing "
                          "else. The FIRST check whose verdict line printed decides it; what the "
                          "generic tools show afterwards is context for what_is_wrong, never an "
                          "override, and a label outside the selector's list is a wrong answer. "
                          "(Measured: a check printed its VERDICT and the verdict still carried "
                          "a label the selector does not have.)")
            else:
                # 02-12-2026: was "the family this blueprint confirms or 'normal'" - a cage that turned two
                # seen faults into 'normal' in the pilot. _JUDGEMENT now governs the verdict; the blueprint's
                # fault is what to look for, not the only allowed answer.
                commit = ("The blueprint tells you what to look for and how; it does not limit what you may "
                          "conclude. Run its decisive check before you commit.")
            extra = ("\n\nBLUEPRINT FOR THIS PROBLEM (given to you; it was not inferred from "
                     "the evidence): %s\nFollow its method. Still VERIFY its problem "
                     "signature with your own queries - if a discriminating check FAILS, say "
                     "so explicitly rather than forcing the blueprint's conclusion onto "
                     "contradicting evidence. If a check needs a quantity the fixed tools "
                     "cannot compute, compute it with run_python rather than abstaining. "
                     "%s\n%s" % (sk.name, commit, sk.body))
            if CTX.bp_def is not None:
                extra += ("\n\nTHE BLUEPRINT'S OWN SCRIPTS are available through "
                          "blueprint_tool: run the exact commands the blueprint's steps "
                          "show, passing $TRACE, $WORK and $DUMP where the blueprint writes "
                          "its path variables - they are expanded for you. Prefer "
                          "blueprint_tool for the blueprint's steps; the six fixed tools "
                          "and run_python stay available for anything else.")
        _WORKER = (_BP_WORKER if CTX.bp_only else worker_sys) + extra
        _SYNTH = (_BP_SYNTH if CTX.bp_only else synth_sys) + extra
        tr.event("skill_injected", skill_name=sk.name, body=sk.body, given=True)
        tr.meta["skill_given"] = sk.name
    if problem_hint:
        hint = ("\n\nWhat the operator reports: " + problem_hint +
                "\nThat is a symptom, not a diagnosis. Confirm or reject it from the evidence.")
        _WORKER = _WORKER + hint
        _SYNTH = _SYNTH + hint
        tr.meta["problem_hint"] = problem_hint
    if CTX.logs is not None and not CTX.bp_only:
        _WORKER = _WORKER + _LOGS_NOTE + (_CODE_NOTE if CTX.repo is not None else "")
        _SYNTH = _SYNTH + _LOGS_NOTE + (_CODE_NOTE if CTX.repo is not None else "")
    hp = _host_profile(run_dir)
    if hp:
        _WORKER = _WORKER + hp
        _SYNTH = _SYNTH + hp
        tr.meta["host_profile"] = "single_namespace"

    try:
        final = build_graph().invoke({"run_id": run_id, "shown_id": shown,
                                      "findings": [], "worker_stats": [], "round": 1},
                                     {"recursion_limit": 60})
        dx = unmask_diagnosis(final.get("diagnosis"), guard, tr)
    except Exception as e:                                              # noqa: BLE001
        tr.event("error", error=repr(e))
        tr.finalize(None, "error", wall_s=round(time.time() - t0, 1))
        if transcript_path:
            tr.write(transcript_path)
        CTX.sb.close()
        raise
    finally:
        _WORKER, _SYNTH = worker_sys, synth_sys

    stats = final.get("worker_stats") or []
    n_calls = sum(s["tool_calls"] for s in stats)
    tr.event("scratchpad", findings=final.get("findings") or [])
    tr.event("computed", computed=CTX.computed)
    tr.event("code_snippets", snippets=CTX.snippets)
    out = {
        "run_id": run_id, "diagnosis": dx,
        "ranked_services": None, "ranked_candidates": None,
        "trajectory": [{"step": i, "tool": s["node"], "service": None}
                       for i, s in enumerate(stats)],
        "n_tool_calls": n_calls,
        "n_code_snippets": len(CTX.snippets),
        "n_findings": len(final.get("findings") or []),
        "n_computed": len(CTX.computed),
        "bytes_touched": CTX.bytes,
        "tokens": {"in": CTX.tok_in, "out": CTX.tok_out},
        "model": config.model_id(), "wall_s": round(time.time() - t0, 1),
        "transcript_file": transcript_path,
        "skill_selected": (skills[0].name if (skills and skill_given) else None),
        "skill_confidence": None, "brief_injected": False, "n_claims": None,
    }
    tr.finalize(dx, "submitted" if dx else "no_diagnosis",
                tokens={"in": CTX.tok_in, "out": CTX.tok_out},
                bytes_touched=CTX.bytes, n_tool_calls=n_calls, wall_s=out["wall_s"])
    if transcript_path:
        tr.write(transcript_path)
    CTX.sb.close()
    return out


if __name__ == "__main__":
    # usage: python agent_v2.py <run_dir> [<blueprint.md>] [--blueprint-only]
    # --hint "<symptom>" injects an operator report (a symptom, never a diagnosis).
    hint = None
    _av = sys.argv[1:]
    if "--hint" in _av:
        i = _av.index("--hint")
        hint = _av[i + 1]
        _av = _av[:i] + _av[i + 2:]
    argv = [a for a in _av if a != "--blueprint-only"]
    bp_only = "--blueprint-only" in _av
    rd = argv[0]
    bp = argv[1] if len(argv) > 1 else None
    tp = os.environ.get("RCA_TRANSCRIPT",
                        os.path.join("transcripts", "v2",
                                     os.path.basename(rd.rstrip("/")) + ".json"))
    o = diagnose(rd, blueprint=bp, blueprint_only=bp_only, transcript_path=tp,
                 problem_hint=hint)
    print(json.dumps(o, indent=2, default=str))


# --------------------------------------------------------------------------------------
# Interactive follow-up. After a run has committed to a verdict, a human can ask it
# questions, and it answers with the SAME tools, the same guard discipline and the same
# transcript format as the run itself - so a chat answer is as auditable as a verdict.
#
# This is one tool-calling thread, not the plan/work/review graph: a question is one
# worker's worth of work, and the graph exists to decompose an investigation, which a
# question already is. note_finding is dropped (there is no synthesiser to write to) and
# submit_diagnosis is dropped (the verdict already exists); everything else is identical.
# --------------------------------------------------------------------------------------
# Raised 20 Oct from 14 to 30, same reason as MAX_WORKER_STEPS above: a follow-up question
# can now need several pages of one tool's result, not just one shot at it.
MAX_CHAT_STEPS = int(os.environ.get("ABL_CHAT_STEPS", "30"))

_CHAT_SYS = (
    "You are the investigator that just analysed a Linux kernel trace of a microservice "
    "incident and committed to a verdict. An operator now asks you follow-up questions.\n"
    "- Answer from evidence. When a question needs data, use your tools - do not answer "
    "from memory of the run alone if a query can check it. For anything the fixed tools "
    "cannot express (joins, distributions, rankings, correlations), write and run code "
    "with run_python.\n"
    "- Give numbers, time windows (HH:MM:SS) and pid_ns ids, briefly.\n"
    "\n" + _V2_PAGING +
    "- CHARTS: you can draw one. In run_python, print exactly one line of the form\n"
    '  PLOT {"title": "...", "kind": "line", "xlabel": "s of day", "ylabel": "...", '
    '"x": [..], "series": [{"name": "...", "y": [..]}]}\n'
    "  kind is line or bar; with kind bar, x may be a list of string labels. Keep each "
    "series under 600 points (bucket first). The operator screen renders the PLOT line "
    "as a real chart, so when a question asks for a graph, produce one.\n"
    "- If the exact quantity asked for is not in the trace (e.g. request latency), say so "
    "in one sentence - then chart the nearest thing the trace DOES record (e.g. scheduler "
    "or network event rates) and state exactly what the chart shows instead.\n"
    "- If the evidence cannot answer the question at all, say exactly that and what is "
    "missing.\n"
    "- Never invent events, processes or values not present in tool output.")


class Chat:
    """A follow-up conversation grounded in a finished run. One instance per run."""

    def __init__(self, run_dir, skill=None, blueprint=None, diagnosis=None, findings=None,
                 computed=None, index_root=None, restore=None, code_root=None):
        run_id = os.path.basename(run_dir.rstrip("/"))
        # enabled=False: the run's verdict was already unmasked for the human, so chat must
        # speak real names too - a masked alias would not match the question being asked.
        guard = leakguard.Guard(enabled=False)
        tr = T.Transcript(run_id, method="agent_v2-chat", condition="chat")
        self.ctx = Ctx(run_dir, guard, tr, run_id, index_root=index_root)
        if blueprint:
            bp_skill, bp_tools = blueprints.load(blueprint)
            skill = skill or bp_skill
            if bp_tools:
                self.ctx.bp = blueprints.Runner(bp_tools, run_dir,
                                                workdir=os.path.join(os.getcwd(),
                                                                     "bp_work", run_id))
                self.ctx.bp_def = blueprints.make_tool_def(bp_tools)
        sysp = _CHAT_SYS
        if skill is not None:
            sysp += "\n\nBLUEPRINT USED IN THE INVESTIGATION:\n" + skill.body
        seed = []
        if diagnosis:
            seed.append("YOUR SUBMITTED VERDICT:\n" + json.dumps(diagnosis, indent=1))
        if findings:
            seed.append("FINDINGS YOUR WORKERS RECORDED:\n" + "\n".join(
                "- [%s] %s" % (f.get("_from", "?"),
                               json.dumps({k: v for k, v in f.items()
                                           if not k.startswith("_")}))
                for f in findings))
        if computed:
            seed.append("RAW OUTPUT OF CODE YOUR WORKERS RAN:\n" + "\n".join(
                "- [%s] %s\n%s" % (c.get("node", "?"), c.get("why") or "",
                                   (c.get("output") or "")[:COMPUTED_OUT_CAP])
                for c in computed)[:COMPUTED_TOTAL_CAP])
        if seed:
            sysp += ("\n\nCONTEXT FROM THE RUN YOU JUST FINISHED:\n\n" + "\n\n".join(seed))
        # _worker_tools() reads the module-global CTX, which is not this chat's ctx yet -
        # build the base list, then add this ctx's own blueprint tool explicitly.
        self.tools = [t for t in _worker_tools()
                      if t["name"] not in ("note_finding", "blueprint_tool")
                      and t["name"] not in logtool.TOOL_NAMES
                      and not t["name"].startswith("code_")]
        if self.ctx.bp_def is not None:
            self.tools.append(add_paging(self.ctx.bp_def))
        code_note = ""
        if code_root:
            import coderepo
            self.ctx.repo = coderepo.CodeRepo(code_root)
            self.tools += [add_paging(t) for t in coderepo.TOOL_DEFS]
        if os.path.isdir(os.path.join(run_dir, "logs")):
            self.ctx.logs = logtool.LogTools(run_dir, repo=self.ctx.repo)
            self.tools += [add_paging(t) for t in logtool.TOOL_DEFS
                           + ([logtool.LOG_TO_CODE_DEF] if code_root else [])]
            sysp += _LOGS_NOTE
            code_note = (
                chr(10) * 2 +
                "CODE REPOSITORY CONNECTED at %s. Explore it read-only with code_tree, "
                "code_grep and code_read - grep first, then read only the region a match "
                "points at, never whole trees. When the trace evidence suggests a code-level "
                "cause, find the responsible file and QUOTE the exact lines as path:line in "
                "your answer. If the code contradicts a hypothesis, say so. Keep trace "
                "evidence primary: the code explains a mechanism, the trace proves it "
                "happened." % self.ctx.repo.root)
        if restore:
            # Resuming a stored conversation: the thread IS the context, so nothing is
            # rebuilt - the system prompt, seed and every earlier turn arrive verbatim.
            self.msgs = list(restore.get("msgs") or [])
            self.turn = int(restore.get("turn") or 0)
            # a repo connected after the thread began is announced mid-thread, once
            if code_note and not any(
                    "CODE REPOSITORY CONNECTED" in str(m.get("content") or "")
                    for m in self.msgs):
                self.msgs.append({"role": "system", "content": code_note.strip()})
            self.ctx.event("chat_resume", turns=self.turn, messages=len(self.msgs))
        else:
            self.msgs = [{"role": "system", "content": sysp + code_note}]
            self.turn = 0
            self.ctx.event("chat_open", system=sysp, tools=[t["name"] for t in self.tools])

    def ask(self, question: str) -> str:
        """Answer one question. Blocking; every model call and tool call is recorded in
        self.ctx.tr as it happens, so a poller watching the transcript sees the work live."""
        global CTX
        CTX = self.ctx           # _call/_exec_tool read the module global, same as the graph
        CANCEL.clear()
        self.turn += 1
        node = "chat%d" % self.turn
        self.ctx.event("chat_question", node=node, text=question)
        self.msgs.append({"role": "user", "content": question})
        for step in range(MAX_CHAT_STEPS):
            m = _call(_trim_thread(self.msgs, node, step), self.tools, node, step)
            a = {"role": "assistant", "content": m.content or ""}
            if m.tool_calls:
                a["tool_calls"] = [{"id": c.id, "type": "function",
                                    "function": {"name": c.function.name,
                                                 "arguments": c.function.arguments}}
                                   for c in m.tool_calls]
            self.msgs.append(a)
            if not m.tool_calls:
                self.ctx.event("chat_answer", node=node, text=m.content or "")
                return m.content or ""
            for c in m.tool_calls:
                try:
                    args = json.loads(c.function.arguments or "{}")
                except Exception:                                       # noqa: BLE001
                    args = {}
                self.msgs.append({"role": "tool", "tool_call_id": c.id,
                                  "content": _exec_tool(c.function.name, args, node, step)})
        # out of steps: one final call with no tools forces a text answer from what it has
        self.msgs.append({"role": "user", "content":
                          "You are out of tool steps. Answer now from what you have seen."})
        m = _call(_trim_thread(self.msgs, node, MAX_CHAT_STEPS), [], node, MAX_CHAT_STEPS)
        self.msgs.append({"role": "assistant", "content": m.content or ""})
        self.ctx.event("chat_answer", node=node, text=m.content or "")
        return m.content or ""

    def snapshot(self) -> dict:
        """Everything needed to resume this conversation later, in another process."""
        return {"msgs": self.msgs, "turn": self.turn}

    def close(self):
        self.ctx.sb.close()
