"""Z4: one published memory system through LSREP (docs/specs/Z4_LSREP_MEMORY_SYSTEMS.md).

LSREP is the protocol; the memory is the system's own. The runner's part, identical for every
system and to FINAL: the history's exchanges in order on FINAL's clock (experiments/z2/clock.py
table — the same sessions, so the same checkpoints), FINAL's questions, and the checkpoint rule:
at checkpoint T the store holds exactly exchanges 1..T, and every question of T is searched before
exchange T+1 is ingested. The system's part: its own write path, one exchange at a time at the time
it happened (maintainer, 2026-11-07), and its own search (top MEMORIES). The plugs are
run_baseline.py's (Graphiti, Mem0, A-Mem, with their counted repairs), unchanged; only the view of
an exchange differs from LoCoMo's: one person and an assistant, not two named speakers.

FINAL's background model runs every system's LLM work through an Ollama tag with its full window
(Z4_MODEL, num_ctx WINDOW) — checked before anything is ingested, because Ollama's default here is
32,768 and it cuts an over-window prompt silently.

Stopping is safe at any moment. At every session end the store is closed, saved (snapshot/) and
reopened; a stop goes back to the last snapshot and continues from its next exchange — never one
exchange twice into one store. Hits already saved are kept. An exchange the system cannot ingest is
retried, then recorded in skipped.jsonl with its reason (a result about the system, never fixed for
it) — unless Ollama itself is down, or SKIP_RUN exchanges fail in a row: then the stage stops
loudly, because a skip that fires on everything is an outage, not a result.

A step that HANGS cannot be ended from inside (Graphiti's Kuzu spins at 100% CPU after an internal
error). So `search` runs in a worker process under a supervisor: STALL_MINUTES with no model reply and
no step finished, and the worker is killed, the hung step recorded in hung.jsonl, and the worker
restarted from the last snapshot. A step hung HANG_TRIES times is not tried again: an exchange is
skipped (skipped.jsonl, as above), a search saved as an empty hit marked `failed`.

    cd experiments/final/baselines
    UV_PROJECT_ENVIRONMENT=$PWD/.venv uv run --no-sync python lsrep.py search --system mem0 \\
        --history S3 --asks <asks.json> --out <dir>
    UV_PROJECT_ENVIRONMENT=$PWD/.venv uv run --no-sync python lsrep.py wrap --system mem0 \\
        --history S3 --asks <asks.json> --search <dir> --ice-units <FINAL's local-read-S3> --out <dir>
"""

import argparse
import asyncio
import gc
import json
import os
import pickle
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import run_baseline as B

sys.path.insert(0, str(B.ROOT))
from experiments.z2.clock import table  # noqa: E402 — stdlib only, shared with ICE's replay

POLICY = "ice-z4-lsrep-1"
Z4_MODEL, WINDOW = "gemma4-e4b-z4", 131_072          # FINAL's gemma4:e4b, its full window
# Every system's LLM work at temperature 0, as ICE's own background calls (maintainer, 2026-11-14):
# the model is already substituted, so its decoding is held fixed — only the memory differs.
TEMPERATURE = 0
# Gemma 4 thinks before answering unless a call turns it off, and it decides per prompt. ICE's
# background calls turn it off (src/workers/bg_client_factory.py: reasoning_effort "none"); A-Mem's
# call path (LiteLLM -> /api/generate) does not elicit it. Graphiti's OpenAI-compatible calls did think
# (~570 generated tokens per call, mostly hidden; maintainer 2026-11-26: Graphiti re-run without it).
# Mem0's own Ollama client passes no thinking setting (Mem0 2.2.1's reasoning_effort option is not sent
# to Ollama), so it thought on every call (maintainer 2026-11-28: Mem0 re-run without it, think=False
# on its client's chat call — Ollama's own switch, the same "off" as ICE's reasoning_effort "none").
GRAPHITI_REASONING_EFFORT = "none"
MEM0_THINK = False
RETRIES = (5, 30, 120)                                # seconds before each retry of one exchange
# A-Mem calls LiteLLM with no timeout, so a reply that never ends (its JSON looping on repeated tags)
# waited LiteLLM's default 600 s; A-Mem then stores the note unevolved and counts the fallback. The
# slice (2026-11-22): 498 calls ended in <= 22.6 s, 2 hung to 600 s. 180 s ends a hung call sooner
# with the same outcome, and cuts no call the slice saw finish.
AMEM_TIMEOUT = 180
SKIP_RUN = 5                                           # this many skipped in a row: stop, it is an outage
# A hang (2026-11-27/28: Graphiti's Kuzu threw `unordered_map::at`, then its next query spun at 100%
# CPU — B and ICE2 sat for hours with no model call, and every restart replayed into the same place).
# Healthy Graphiti lanes went at most ~10 min between model replies (all Z4 token logs, 2026-11-28;
# 99.9% of gaps under 2 min), so 20 min with no reply and no step finished is a hang, never a slow step.
STALL_MINUTES = 20
HANG_TRIES = 2                                         # a step hung (or crashed) this often is skipped, not tried again
# A crash (2026-12-10/12, Graphiti on STUDENT, B, STORY, CIRCUIT): Kuzu threw `unordered_map::at`, then the worker
# died by a signal (SIGSEGV / SIGABRT). Nothing recorded the step, so each restart rewound to the last session end
# and replayed into the same exchange (STUDENT resumed at 512 ten times). A crash is now recorded like a hang.
CRASH_SIGNALS = (-11, -6, -7, -4, -8)                  # SIGSEGV, SIGABRT, SIGBUS, SIGILL, SIGFPE as Popen reports them
# Saved after EVERY exchange, not only at session ends, so a crash rewinds one exchange, not a session (maintainer
# 2026-12-12). Kept copies (Z4_KEEP_CHECKPOINTS) stay at session ends only. Graphiti's store: 0.4 s a save (608 MB,
# B's final graph) against 60-160 s an exchange.
EVERY_EXCHANGE = {"graphiti"}
POLL_SECONDS = 15
BEAT, HUNG = "heartbeat.json", "hung.jsonl"


def exchanges(history, originals):
    """[(turn, time, messages)] on FINAL's clock, and the checkpoint turns (session ends)."""
    clock = table(history, originals)
    times = [datetime.fromisoformat(t) for t in clock["turn_times"]]
    out = []
    for r, when in zip(originals, times):
        msgs = [dict(role=role, content=text) for role, text in (("user", r["prompt"]), ("assistant", r["response"]))
                if text]
        out.append((r["turn_number"], when, msgs))
    return out, {s["last_turn"] for s in clock["sessions"]}


def by_checkpoint(asks, ends):
    """{checkpoint turn: [ask]} for every ask searched; an ask off a session end is a protocol error."""
    out = {}
    for a in B.questions(asks):
        if a["checkpoint_turn"] not in ends:
            raise SystemExit(f"{a['id']}: checkpoint {a['checkpoint_turn']} is not a session end on FINAL's clock")
        out.setdefault(a["checkpoint_turn"], []).append(a)
    return out


def turn_of(name):
    """The exchange an episode or note was added as ("turn-N" -> N)."""
    return int(str(name).removeprefix("turn-"))


def labelled(msgs):
    """The exchange as Graphiti and A-Mem read text: each message names who said it."""
    return [dict(m, content=f"{m['role']}: {m['content']}") for m in msgs]


# Every search returns pieces: {text, source_turns}. The text is exactly what the system's own search
# gives the answerer; source_turns is the exchanges the system ITSELF records the piece as coming from
# (LSREP's grader judges a piece only if it cites a turn that holds the answer). Nothing in a system
# changes; only its own record is read.

class Graphiti(B.GraphitiMemory):
    """Source: each fact's own episode list (Graphiti keeps every episode a fact was drawn from).
    Every model call goes out with reasoning_effort GRAPHITI_REASONING_EFFORT (thinking off)."""

    def __init__(self, store):
        super().__init__(store)
        create = self.g.llm_client.client.chat.completions.create

        async def no_thinking(*args, **kwargs):
            kwargs["extra_body"] = {**(kwargs.get("extra_body") or {}), "reasoning_effort": GRAPHITI_REASONING_EFFORT}
            return await create(*args, **kwargs)
        self.g.llm_client.client.chat.completions.create = no_thinking

    def stats(self):
        return dict(super().stats(), reasoning_effort=GRAPHITI_REASONING_EFFORT)

    async def add(self, when, sid, msgs):
        await super().add(when, sid, labelled(msgs))

    async def search(self, question):
        from graphiti_core.nodes import EpisodicNode
        edges = await self.g.search(question, num_results=B.MEMORIES)
        uuids = sorted({u for e in edges for u in (e.episodes or [])})
        names = {n.uuid: n.name for n in await EpisodicNode.get_by_uuids(self.g.driver, uuids)} if uuids else {}
        return [dict(text=B.fact_text(e), source_turns=sorted({turn_of(names[u]) for u in e.episodes or [] if u in names}))
                for e in edges]

    async def close(self):
        """Kuzu's own driver.close() is a no-op (it relies on GC): close its connection and database
        so the files on disk are complete before they are copied."""
        self.g.driver.client.close()
        self.g.driver.db.close()
        self.g = None
        gc.collect()


class Mem0(B.Mem0Memory):
    """Mem0's own use: it remembers facts about its user, from the user's and assistant's messages.
    Source: its own history of each memory (every ADD and UPDATE), stamped with the clock session_clock
    sets to the exchange's time — FINAL's clock gives every exchange its own time, so a stamp names
    exactly one exchange (turn_at, set by the loop). Every model call goes out with think=MEM0_THINK."""

    USER = "user"
    turn_at = {}                                   # exchange time (UTC isoformat) -> turn

    def __init__(self, store):
        super().__init__(store)
        chat = self.m.llm.client.chat

        def no_thinking(*args, **kwargs):
            return chat(*args, **{**kwargs, "think": MEM0_THINK})
        self.m.llm.client.chat = no_thinking

    def stats(self):
        return dict(think=MEM0_THINK)

    async def add(self, when, sid, msgs):
        import mem0.configs.prompts
        import mem0.memory.main
        with B.session_clock(when, (mem0.configs.prompts, mem0.memory.main)):
            self.m.add(msgs, user_id=self.USER, metadata=dict(exchange=sid, date=when.isoformat()))

    async def search(self, question):
        found = self.m.search(question, filters=dict(user_id=self.USER), top_k=B.MEMORIES)
        items = found.get("results", found) if isinstance(found, dict) else found
        return [dict(text=i.get("memory", "") + (f" (from {i['metadata']['date'][:10]})" if i.get("metadata", {}).get("date") else ""),
                     source_turns=self.sources(i["id"])) for i in items]

    def sources(self, memory_id):
        stamps = [h.get("created_at") if h.get("event") == "ADD" else h.get("updated_at")
                  for h in self.m.history(memory_id) if h.get("event") in ("ADD", "UPDATE")]
        return sorted({self.turn_at[t] for t in stamps if t in self.turn_at})

    async def close(self):
        self.m.vector_store.client.close()
        self.m.close()
        self.m = None
        gc.collect()


class AMem(B.AMemMemory):
    """A-Mem's store lives in memory; its state is saved with the retriever's own save format.
    Source: the note each piece is (one note per message, so its exchange). Its search gives one text
    block; the pieces are that block cut at its own note boundaries — the same retriever indices and
    link walk as find_related_memories_raw, so joined they are exactly its block (a test checks)."""

    note_turn = None

    async def add(self, when, sid, msgs):
        self.note_turn = self.note_turn or {}
        for m in labelled(msgs):                   # one note per message; it names who said it
            self.note_turn[self.m.add_note(m["content"], time=when.strftime("%Y-%m-%d %H:%M"))] = turn_of(sid)

    async def search(self, question):
        if not self.m.memories:
            return []
        notes = list(self.m.memories.values())
        k = B.MEMORIES
        pieces = []
        for i in self.m.retriever.search(question, k):
            pieces.append(notes[i])
            j = 0
            for n in notes[i].links:
                if not self.mod.valid_link(n, len(notes)):
                    continue
                pieces.append(notes[n])
                if j >= k:
                    break
                j += 1
        line = lambda m: ("talk start time:" + m.timestamp + "memory content: " + m.content + "memory context: "
                          + m.context + "memory keywords: " + str(m.keywords) + "memory tags: " + str(m.tags) + "\n")
        return [dict(text=line(m), source_turns=[(self.note_turn or {})[m.id]] if m.id in (self.note_turn or {}) else [])
                for m in pieces]

    def save_state(self, d):
        d.mkdir(parents=True, exist_ok=True)
        self.m.retriever.save(str(d / "retriever.pkl"), str(d / "embeddings.npy"))
        with open(d / "notes.pkl", "wb") as f:
            pickle.dump(dict(memories=self.m.memories, evo_cnt=self.m.evo_cnt, calls=self.calls,
                             failures=dict(self.mod.FAILURES), note_turn=self.note_turn or {}), f)

    def load_state(self, d):
        with open(d / "notes.pkl", "rb") as f:
            state = pickle.load(f)
        self.m.memories, self.m.evo_cnt, self.calls = state["memories"], state["evo_cnt"], state["calls"]
        self.note_turn = state["note_turn"]
        self.mod.FAILURES.clear()
        self.mod.FAILURES.update(state["failures"])
        self.m.retriever.load(str(d / "retriever.pkl"), str(d / "embeddings.npy"))


SYSTEMS = {"graphiti": Graphiti, "mem0": Mem0, "amem": AMem}
IN_MEMORY = {"amem"}


def ollama_ready():
    """None when the Z4 tag answers with its full window, else why not."""
    try:
        req = urllib.request.Request(f"{B.OLLAMA}/api/show", data=json.dumps(dict(model=Z4_MODEL)).encode(),
                                     headers={"Content-Type": "application/json"})
        params = json.loads(urllib.request.urlopen(req, timeout=30).read()).get("parameters", "")
    except Exception as exc:  # noqa: BLE001 — reported, never swallowed
        return f"Ollama tag {Z4_MODEL} not reachable: {exc}"
    window = next((int(line.split()[1]) for line in params.splitlines() if line.startswith("num_ctx")), None)
    return None if window == WINDOW else f"{Z4_MODEL} has num_ctx {window}, not {WINDOW}"


def ollama_up():
    try:
        urllib.request.urlopen(f"{B.OLLAMA}/api/version", timeout=10)
        return True
    except Exception:  # noqa: BLE001
        return False


# Revision 38 (maintainer 2026-12-04): Z4 kept one store per history, overwritten at each session end, so a past
# checkpoint could only be rebuilt (points.py). With Z4_KEEP_CHECKPOINTS=1 every session end's store is also copied
# to <instance>/checkpoints/cp-<turn>/ and never overwritten. Off by default: a finished run is unchanged.
KEEP_CHECKPOINTS = os.environ.get("Z4_KEEP_CHECKPOINTS") == "1"
MARK = "z4-progress.json"                              # written LAST into a snapshot: present = complete


class Store:
    """One system's store for one history: open, closed and saved at session ends, restored on resume.
    A snapshot carries its own progress mark, so the store and the turn it reached never disagree."""

    def __init__(self, system, d, turn_at=None):
        self.system, self.d = system, d
        self.live = d / "store"
        self.memory = None
        self.turn_at = turn_at or {}

    def snapshots(self):
        return [self.d / n for n in ("snapshot", "snapshot.tmp", "snapshot.old")]

    def latest(self):
        """The newest complete snapshot (a stop mid-swap may leave it under .tmp or .old), or None."""
        found = [(json.loads((p / MARK).read_text())["turn"], p) for p in self.snapshots() if (p / MARK).exists()]
        return max(found)[1] if found else None

    async def open(self):
        self.memory = SYSTEMS[self.system](self.live)
        self.memory.turn_at = self.turn_at
        await self.memory.setup()

    async def restore(self):
        """Back to the newest complete snapshot (or to nothing): whatever was ingested after it is
        dropped. Returns the last turn the store holds (0 for none)."""
        snap = self.latest()
        if self.live.exists():
            shutil.rmtree(self.live)
        if snap and self.system not in IN_MEMORY:
            shutil.copytree(snap, self.live)
            (self.live / MARK).unlink()
        self.live.mkdir(parents=True, exist_ok=True)
        await self.open()
        if snap and self.system in IN_MEMORY:
            self.memory.load_state(snap)
        elif snap:
            self.carry(json.loads((snap / MARK).read_text()).get("stats"))
        return json.loads((snap / MARK).read_text())["turn"] if snap else 0

    def carry(self, stats):
        """An on-disk system is reopened at every snapshot as a fresh object: its counted repairs
        (Graphiti's wrapped_list) go with it, so done.json's stats count the whole history
        (2026-11-22: the slice's 12 repairs were reported as none)."""
        if stats and stats.get("repairs") and hasattr(self.memory, "g"):
            self.memory.g.llm_client.repairs.update(stats["repairs"])

    async def save(self, turn, keep=True):
        """Close, copy whole, mark, reopen. The copy replaces the old one only once marked complete.
        keep=False (a save between session ends): no kept checkpoint copy."""
        snap, tmp, old = self.snapshots()
        for p in (tmp, old):
            if p.exists():
                shutil.rmtree(p)
        kept = B.stats(self.memory)
        if self.system in IN_MEMORY:
            self.memory.save_state(tmp)
        else:
            await self.memory.close()
            shutil.copytree(self.live, tmp)
        B.write_json(tmp / MARK, dict(turn=turn, at=time.strftime("%Y-%m-%d %H:%M:%S"), stats=kept))
        if snap.exists():
            snap.replace(old)
        tmp.replace(snap)
        if old.exists():
            shutil.rmtree(old)
        if KEEP_CHECKPOINTS and keep:              # revision 38: the store as it stood at every session end, kept
            kept_copy = self.d / "checkpoints" / f"cp-{turn}"
            if not kept_copy.exists():
                shutil.copytree(snap, kept_copy.with_name(kept_copy.name + ".tmp"))
                kept_copy.with_name(kept_copy.name + ".tmp").replace(kept_copy)
        if self.system not in IN_MEMORY:
            await self.open()
            self.carry(kept)


async def ingest(memory, turn, when, msgs, d):
    """One exchange through the system's own write path. Returns None, or the reason it was skipped."""
    for wait in (*RETRIES, None):
        try:
            await memory.add(when, f"turn-{turn}", msgs)
            return None
        except Exception as exc:  # noqa: BLE001 — retried, then recorded; an outage stops the stage
            if not ollama_up():
                raise RuntimeError(f"Ollama is down at exchange {turn}; stopping (resume continues from the snapshot)") from exc
            if wait is None:
                return skip(d, turn, f"{type(exc).__name__}: {exc}"[:500], f"after {len(RETRIES)} retries")
            print(f"WARNING: exchange {turn} failed ({type(exc).__name__}); retry in {wait}s", file=sys.stderr, flush=True)
            await asyncio.sleep(wait)


def skip(d, turn, reason, how):
    with open(d / "skipped.jsonl", "a") as f:
        f.write(json.dumps(dict(turn=turn, reason=reason)) + "\n")
    print(f"WARNING: exchange {turn} skipped {how}: {reason}", file=sys.stderr, flush=True)
    return reason


def skipped_upto(d, start):
    """On resume: only the skips the restored store already reflects, one per exchange. A skip after
    the snapshot belongs to the part that was dropped — its exchange is tried again — so keeping it
    would count an exchange skipped that the store may end up holding, or count it twice."""
    path = d / "skipped.jsonl"
    if not path.exists():
        return
    kept = {}
    for line in path.read_text().splitlines():
        s = json.loads(line)
        if s["turn"] <= start:
            kept[s["turn"]] = s
    path.write_text("".join(json.dumps(s) + "\n" for s in kept.values()))


def beat(d, phase, key):
    """The supervisor's clock: the step now running. Rewritten at every step, touched at every model reply."""
    B.write_json(d / BEAT, dict(phase=phase, key=key, pid=os.getpid()))


def beat_on_replies(path):
    """Touch the heartbeat at every HTTP reply in this process: every system's LLM and embedder calls go
    through httpx (OpenAI's and Ollama's clients, LiteLLM). It only observes — no request or reply changes."""
    import httpx

    def touch():
        try:
            os.utime(path)
        except OSError:
            pass

    plain, pooled = httpx.Client.send, httpx.AsyncClient.send

    def send(self, *a, **k):
        reply = plain(self, *a, **k)
        touch()
        return reply

    async def asend(self, *a, **k):
        reply = await pooled(self, *a, **k)
        touch()
        return reply

    httpx.Client.send, httpx.AsyncClient.send = send, asend


def hangs(d):
    """{(phase, key): times that step hung}, from the supervisor's record."""
    path, out = d / HUNG, {}
    for line in (path.read_text().splitlines() if path.exists() else []):
        h = json.loads(line)
        out[(h["phase"], str(h["key"]))] = out.get((h["phase"], str(h["key"])), 0) + 1
    return out


def hung_out(hung, phase, key):
    """None, or why this step is not tried again."""
    n = hung.get((phase, str(key)), 0)
    return (f"hung or crashed {n} times (no model reply for {STALL_MINUTES} min, or the process died by a signal)"
            if n >= HANG_TRIES else None)


def supervise(argv, d):
    """Run the search in a worker process; restart it when it hangs. Returns the worker's exit code
    once it ends on its own (done, or a loud stop)."""
    import signal
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))    # a runner's stop ends the worker too, never orphans it
    d.mkdir(parents=True, exist_ok=True)
    path = d / BEAT
    while True:
        B.write_json(path, dict(phase="start", key="-", pid=None))
        worker = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), *argv, "--worker"])
        try:
            while worker.poll() is None:
                time.sleep(POLL_SECONDS)
                idle = time.time() - path.stat().st_mtime
                if idle < STALL_MINUTES * 60 or worker.poll() is not None:
                    continue
                step = json.loads(path.read_text())
                worker.kill()
                worker.wait()
                with open(d / HUNG, "a") as f:
                    f.write(json.dumps(dict(phase=step["phase"], key=step["key"], idle_minutes=round(idle / 60, 1),
                                            at=time.strftime("%Y-%m-%d %H:%M:%S"))) + "\n")
                print(f"WARNING: {step['phase']} {step['key']} hung ({idle / 60:.0f} min with no model reply); "
                      "worker killed, restarting from the last snapshot", file=sys.stderr, flush=True)
                if hangs(d)[(step["phase"], str(step["key"]))] > HANG_TRIES:   # past skipping: a step that cannot be
                    print(f"ERROR: {step['phase']} {step['key']} hung {HANG_TRIES + 1} times; stopping",  # skipped
                          file=sys.stderr, flush=True)
                    return 3
                break
            else:
                if worker.returncode not in CRASH_SIGNALS:
                    return worker.returncode
                step = json.loads(path.read_text())         # the step it died in: recorded like a hang
                with open(d / HUNG, "a") as f:
                    f.write(json.dumps(dict(phase=step["phase"], key=step["key"], crashed=worker.returncode,
                                            at=time.strftime("%Y-%m-%d %H:%M:%S"))) + "\n")
                print(f"WARNING: {step['phase']} {step['key']} crashed (signal {-worker.returncode}); "
                      "restarting from the last snapshot", file=sys.stderr, flush=True)
                if hangs(d)[(step["phase"], str(step["key"]))] > HANG_TRIES:
                    print(f"ERROR: {step['phase']} {step['key']} hung or crashed {HANG_TRIES + 1} times; stopping",
                          file=sys.stderr, flush=True)
                    return 3
        finally:
            if worker.poll() is None:
                worker.kill()
                worker.wait()


def sliced(turns, asks, limit):
    """A --limit slice (the runner's trial): exchanges 1..limit and the asks of checkpoints within it."""
    if not limit:
        return turns, asks
    return [t for t in turns if t[0] <= limit], [a for a in asks if a["checkpoint_turn"] <= limit]


async def search(system, history, originals, asks, out, check_model=True, limit=None):
    d = out / "instances" / history
    if (d / "done.json").exists():
        return
    if check_model and (why := ollama_ready()):
        raise SystemExit(why)
    B.LLM_MODEL = Z4_MODEL                             # the plugs read it when they are built
    B.GRAPHITI_TEMPERATURE = TEMPERATURE                # Graphiti decodes as Mem0, A-Mem and ICE do
    if os.environ.get("Z4_OLLAMA"):                     # the stage's token recorder (run_z4.py)
        B.OLLAMA = os.environ["Z4_OLLAMA"]              # Mem0's and Graphiti's plugs read it when built
        os.environ["OLLAMA_API_BASE"] = B.OLLAMA         # A-Mem's LiteLLM reads this
    if system == "amem":
        import litellm
        litellm.request_timeout = AMEM_TIMEOUT
    turns, ends = exchanges(history, originals)
    turns, asks = sliced(turns, asks, limit)
    at = by_checkpoint(asks, ends)
    d.mkdir(parents=True, exist_ok=True)
    store = Store(system, d, {when.astimezone(timezone.utc).isoformat(): turn for turn, when, _ in turns})
    beat(d, "open", "-")
    if why := hung_out(hangs(d), "open", "-"):
        raise RuntimeError(f"opening the store {why}; stopping")
    start = await store.restore()
    skipped_upto(d, start)
    hung = hangs(d)
    print(json.dumps(dict(history=history, system=system, resumed_after=start or None)), flush=True)
    started, skipped_in_row = time.time(), 0
    for turn, when, msgs in turns:
        if turn <= start:
            continue
        beat(d, "ingest", turn)
        if why := hung_out(hung, "ingest", turn):
            reason = skip(d, turn, why, "without a try")
        else:
            reason = await ingest(store.memory, turn, when, msgs, d) if msgs else None
        skipped_in_row = skipped_in_row + 1 if reason else 0
        if skipped_in_row >= SKIP_RUN:
            raise RuntimeError(f"{SKIP_RUN} exchanges skipped in a row (last: {reason}); stopping — an outage, not a result")
        B.write_json(d / "ingest-progress.json", dict(turn=turn, of=len(turns)))      # the runner's meter
        if turn not in ends:
            if system in EVERY_EXCHANGE:               # a crash then rewinds this one exchange, not the session
                beat(d, "save", turn)
                if why := hung_out(hung, "save", turn):
                    raise RuntimeError(f"saving the snapshot at {turn} {why}; stopping")
                await store.save(turn, keep=False)
            continue
        for ask in at.get(turn, []):
            path = d / "hits" / f"{ask['id']}.json"
            if not path.exists():
                beat(d, "search", ask["id"])
                failed = hung_out(hung, "search", ask["id"])
                if failed:                         # a system that hangs on a search returns nothing for it
                    print(f"WARNING: search {ask['id']} saved empty: {failed}", file=sys.stderr, flush=True)
                pieces = [] if failed else await store.memory.search(ask["question"])
                B.write_json(path, dict(policy=POLICY, history=history, system=system, ask_id=ask["id"],
                                        checkpoint=turn, question=ask["question"],
                                        memories=[p["text"] for p in pieces],
                                        sources=[p["source_turns"] for p in pieces],
                                        **(dict(failed=failed) if failed else {})))
        beat(d, "save", turn)
        if why := hung_out(hung, "save", turn):
            raise RuntimeError(f"saving the snapshot at {turn} {why}; stopping")
        await store.save(turn)
    skipped = [json.loads(line) for line in (d / "skipped.jsonl").read_text().splitlines()] \
        if (d / "skipped.jsonl").exists() else []
    searches_hung = sorted(p.stem for p in (d / "hits").glob("*.json") if "failed" in json.loads(p.read_text()))
    # a rough size (characters / 4); the cuts themselves are counted from Ollama's own log by the runner
    over_window = [turn for turn, _, msgs in turns if sum(len(m["content"]) for m in msgs) // 4 > WINDOW]
    B.write_json(d / "done.json", dict(policy=POLICY, system=system, history=history, model=Z4_MODEL, window=WINDOW,
                                       exchanges=len(turns), limit=limit, skipped=len(skipped), searches_hung=searches_hung,
                                       hangs=sum(hangs(d).values()), over_window_estimate=over_window,
                                       crashes=sum("crashed" in line for line in
                                                   ((d / HUNG).read_text().splitlines() if (d / HUNG).exists() else [])),
                                       questions=sum(len(v) for v in at.values()), checkpoints=len(at),
                                       last_part_seconds=round(time.time() - started, 1), stats=B.stats(store.memory)))


async def search_kept(system, history, originals, asks, ingest_out, out, check_model=True):
    """Each checkpoint's asks searched on the store KEPT at that session end by an ingest-only run (`search` with no
    asks and Z4_KEEP_CHECKPOINTS=1; maintainer 2026-12-07: ingest once, read after). The kept store is copied into a
    work folder first, so it is never changed. Hits as `search` writes them (`wrap` reads either)."""
    d = out / "instances" / history
    if (d / "done.json").exists():
        return
    if check_model and (why := ollama_ready()):
        raise SystemExit(why)
    B.LLM_MODEL = Z4_MODEL
    B.GRAPHITI_TEMPERATURE = TEMPERATURE
    if os.environ.get("Z4_OLLAMA"):
        B.OLLAMA = os.environ["Z4_OLLAMA"]
        os.environ["OLLAMA_API_BASE"] = B.OLLAMA
    turns, ends = exchanges(history, originals)
    at = by_checkpoint(asks, ends)
    kept = ingest_out / "instances" / history / "checkpoints"
    lacking = sorted(cp for cp in at if not (kept / f"cp-{cp}" / MARK).exists())
    if lacking:
        raise SystemExit(f"{system} {history}: no kept store at checkpoints {lacking[:8]} (ingest not done?)")
    turn_at = {when.astimezone(timezone.utc).isoformat(): turn for turn, when, _ in turns}
    (d / "hits").mkdir(parents=True, exist_ok=True)
    hung = hangs(d)
    for cp in sorted(at):
        todo = [a for a in at[cp] if not (d / "hits" / f"{a['id']}.json").exists()]
        if not todo:
            continue
        work = d / "work"
        if work.exists():
            shutil.rmtree(work)
        store = Store(system, work, turn_at)
        if system not in IN_MEMORY:
            shutil.copytree(kept / f"cp-{cp}", store.live)
            (store.live / MARK).unlink()
        store.live.mkdir(parents=True, exist_ok=True)
        beat(d, "open", cp)
        await store.open()
        if system in IN_MEMORY:
            store.memory.load_state(kept / f"cp-{cp}")
        for ask in todo:
            beat(d, "search", ask["id"])
            failed = hung_out(hung, "search", ask["id"])
            if failed:
                print(f"WARNING: search {ask['id']} saved empty: {failed}", file=sys.stderr, flush=True)
            pieces = [] if failed else await store.memory.search(ask["question"])
            B.write_json(d / "hits" / f"{ask['id']}.json", dict(policy=POLICY, history=history, system=system,
                                                                  ask_id=ask["id"], checkpoint=cp, question=ask["question"],
                                                                  memories=[p["text"] for p in pieces],
                                                                  sources=[p["source_turns"] for p in pieces], kept=True,
                                                                  **(dict(failed=failed) if failed else {})))
        if system not in IN_MEMORY:
            await store.memory.close()
        shutil.rmtree(work)
    searches_hung = sorted(p.stem for p in (d / "hits").glob("*.json") if "failed" in json.loads(p.read_text()))
    B.write_json(d / "done.json", dict(policy=POLICY, system=system, history=history, model=Z4_MODEL, from_kept=True,
                                       questions=sum(len(v) for v in at.values()), checkpoints=len(at),
                                       searches_hung=searches_hung, hangs=sum(hangs(d).values())))


def wrap(system, history, asks, search_out, ice_units, out):
    """The saved hits in FINAL's recent_only frame for the same ask (run_baseline.wrap's units), each
    piece also listed as `selected` with its source turns — what LSREP's grader judges for context
    precision, as it does plain search's chunks. Tokens are characters / 4 (a share within one
    system, so the count's scale cancels)."""
    B.wrap(system, history, asks, search_out, ice_units, out)
    hits = search_out / "instances" / history / "hits"
    for ask in B.questions(asks):
        hit = json.loads((hits / f"{ask['id']}.json").read_text())
        path = out / "units" / system / f"{ask['id']}.json"
        unit = json.loads(path.read_text())
        unit["stage"]["selected"] = [dict(type=system, text=t, source_turns=s, tokens=len(t) // 4)
                                     for t, s in zip(hit["memories"], hit["sources"])]
        B.write_json(path, unit)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="phase", required=True)
    for phase in ("search", "wrap", "search-kept"):
        p = sub.add_parser(phase)
        p.add_argument("--system", choices=sorted(SYSTEMS), required=True)
        p.add_argument("--history", required=True, help="an LSREP history: S1-S9, B, A, SW, LAP, ICE2")
        p.add_argument("--asks", type=Path, required=True, help="the asks file FINAL read for it")
        p.add_argument("--out", type=Path, required=True)
        p.add_argument("--limit", type=int, help="a slice: exchanges 1..N and the asks within them (a trial, not a result)")
        if phase == "wrap":
            p.add_argument("--search", type=Path, required=True, help="the search phase's --out")
            p.add_argument("--ice-units", type=Path, required=True, help="FINAL's read folder (recent_only units)")
        else:
            p.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)   # set by supervise()
        if phase == "search-kept":
            p.add_argument("--ingest", type=Path, required=True, help="the ingest-only run's --out (its kept stores)")
    args = parser.parse_args()
    if args.phase in ("search", "search-kept") and not args.worker:
        return supervise(sys.argv[1:], args.out / "instances" / args.history)
    from experiments.z2.histories import HISTORIES
    asks = json.loads(args.asks.read_text())
    if args.phase == "search":
        beat_on_replies(args.out / "instances" / args.history / BEAT)
        originals = json.loads(HISTORIES[args.history].path("originals").read_text())
        asyncio.run(search(args.system, args.history, originals, asks, args.out, limit=args.limit))
    elif args.phase == "search-kept":
        beat_on_replies(args.out / "instances" / args.history / BEAT)
        originals = json.loads(HISTORIES[args.history].path("originals").read_text())
        asyncio.run(search_kept(args.system, args.history, originals, sliced([], asks, args.limit)[1], args.ingest, args.out))
    else:
        wrap(args.system, args.history, sliced([], asks, args.limit)[1], args.search, args.ice_units, args.out)
    print(json.dumps(dict(history=args.history, system=args.system, phase=args.phase, done=True)), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
