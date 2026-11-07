"""Z4: each memory system's OWN source record, read through the installed libraries (no model call).

Run in the baselines' environment (it holds Graphiti, Mem0 and A-Mem; tests/smoke/test_z4_lsrep.py
covers the loop with fakes in ICE's):

    cd experiments/final/baselines
    UV_PROJECT_ENVIRONMENT=$PWD/.venv uv run --no-sync python check_sources.py

- A-Mem: real notes and its real retriever (all-MiniLM-L6-v2, CPU) — LSREP's pieces joined are
  exactly A-Mem's own find_related_memories_raw block, and each piece names its note's exchange.
- Graphiti: real episodes saved into a real Kuzu store — a fact's episode list resolves to the
  exchanges it was drawn from.
- Mem0: the clock expression Mem0 stamps ADD/UPDATE with, under session_clock, equals LSREP's key
  for that exchange; its real history storage then maps a memory to every exchange that wrote it.
"""

import asyncio
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import lsrep as L

B = L.B
T0 = datetime(2024, 3, 1, 9, 0, tzinfo=timezone.utc)
WHEN = {t: T0 + timedelta(minutes=3 * t) for t in range(1, 7)}
TURN_AT = {w.astimezone(timezone.utc).isoformat(): t for t, w in WHEN.items()}


def check(name, ok, detail=""):
    print(f" {'PASS' if ok else 'FAIL'}  {name}{'  — ' + str(detail) if detail and not ok else ''}")
    return ok


def amem():
    import importlib.util
    from vendor import fetch
    spec = importlib.util.spec_from_file_location("amem_memory_layer", fetch())
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    system = mod.AgenticMemorySystem(model_name="all-MiniLM-L6-v2", llm_backend="ollama", llm_model="unused")
    texts = ["user: my cat is called Tofu", "assistant: Tofu is a lovely name", "user: I moved to Exampleton in May",
             "assistant: Exampleton has good food", "user: Tofu hates the rain", "assistant: many cats do"]
    a = object.__new__(L.AMem)
    a.m, a.mod, a.note_turn = system, mod, {}
    for i, text in enumerate(texts):
        note = mod.MemoryNote(content=text, timestamp=f"2024-03-01 09:{i:02d}", keywords=["k"], context="c",
                              tags=["t"], links=[(i + 2) % len(texts)])
        system.memories[note.id] = note
        system.retriever.add_documents([mod.note_document(note)])
        a.note_turn[note.id] = i // 2 + 1                     # two messages per exchange
    question = "what is the cat called?"
    pieces = asyncio.run(a.search(question))
    block = system.find_related_memories_raw(question, k=B.MEMORIES)
    ok = check("A-Mem: pieces joined == its own find_related_memories_raw block", "".join(p["text"] for p in pieces) == block)
    by_text = {n.content: a.note_turn[n.id] for n in system.memories.values()}
    ok &= check("A-Mem: every piece names its note's exchange",
                all(p["source_turns"] == [next(t for c, t in by_text.items() if c in p["text"])] for p in pieces))
    return ok


def graphiti():
    from graphiti_core.driver.kuzu_driver import KuzuDriver
    from graphiti_core.edges import EntityEdge
    from graphiti_core.nodes import EpisodeType, EpisodicNode
    store = Path(tempfile.mkdtemp(prefix="z4-graphiti-"))
    driver = KuzuDriver(db=str(store / "graph.kuzu"))

    async def run():
        nodes = []
        for t in (2, 5):
            n = EpisodicNode(name=f"turn-{t}", group_id="", source=EpisodeType.message, source_description="chat session",
                             content="x", valid_at=WHEN[t], created_at=WHEN[t])
            await n.save(driver)
            nodes.append(n)
        edge = EntityEdge(source_node_uuid="a", target_node_uuid="b", name="HAS_PET", fact="the user's cat is Tofu",
                          group_id="", created_at=WHEN[5], episodes=[n.uuid for n in nodes] + ["no-such-episode"])

        async def search(question, num_results):
            return [edge]
        g = object.__new__(L.Graphiti)
        g.g = SimpleNamespace(search=search, driver=driver)
        return await g.search("cat?")
    pieces = asyncio.run(run())
    return check("Graphiti: a fact's episodes resolve to its exchanges (an unknown one is left out)",
                 pieces == [dict(text="the user's cat is Tofu", source_turns=[2, 5])], pieces)


def mem0():
    import mem0.configs.prompts
    import mem0.memory.main as main
    from mem0.memory.storage import SQLiteManager
    stamps = {}
    for t in (1, 4):
        with B.session_clock(WHEN[t], (mem0.configs.prompts, main)):
            stamps[t] = main.datetime.now(timezone.utc).isoformat()       # the expression Mem0's ADD/UPDATE write
    ok = check("Mem0: its stamp under session_clock equals LSREP's key for that exchange",
               all(TURN_AT.get(s) == t for t, s in stamps.items()), stamps)
    db = SQLiteManager(str(Path(tempfile.mkdtemp(prefix="z4-mem0-")) / "history.db"))
    db.add_history("m1", None, "cat is Tofu", "ADD", created_at=stamps[1], updated_at=None)
    db.add_history("m1", "cat is Tofu", "cat Tofu hates rain", "UPDATE", created_at=stamps[1], updated_at=stamps[4])
    m = object.__new__(L.Mem0)
    m.m, m.turn_at = SimpleNamespace(history=db.get_history), TURN_AT
    return ok & check("Mem0: a memory's own history names every exchange that wrote it", m.sources("m1") == [1, 4],
                      m.sources("m1"))


if __name__ == "__main__":
    results = [amem(), graphiti(), mem0()]
    print("\nALL PASS" if all(results) else "\nFAIL")
    sys.exit(0 if all(results) else 1)
