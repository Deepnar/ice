"""Every memory Mem0, A-Mem and Graphiti wrote on an LSREP history, with the exchanges it came from (2026-12-19; read only, no model call).

The systems' audit (experiments/final/systems_audit.py) asks of each question whether the system ever WROTE anything from the turns
the answer key cites, before the question was asked. That needs the whole store, not only what a search returned; this reads each
system's final saved store with the system's own format and lists its records:

  mem0      every version of every memory from its own history (ADD, UPDATE), with the exchanges its stamps name, the turn it
            was added and the turn it was changed or deleted (lsrep.Mem0.sources reads the same stamps)
  amem      every note: one per message, so its exchange (lsrep.AMem.note_turn); the note's own text
  graphiti  every fact (edge) with the exchanges of its episodes (lsrep.Graphiti.search reads the same), as the answerer reads it

--locomo: the ten LoCoMo conversations of FINAL's run (run_baseline.py's harness): every Mem0 memory and every Graphiti fact with
the SESSIONS it came from (Mem0's metadata `session`, Graphiti's episode names); A-Mem's notes are the messages themselves, so its
pieces are matched to turns by their text and need no dump. Written to store-dumps/locomo-<system>-<conversation>.json.

Run in the baselines environment, from the repo root:
    experiments/final/baselines/.venv/bin/python experiments/final/baselines/dump_stores.py [--only mem0,amem] [--histories S1,A]
writes logs/z4-run-main/store-dumps/<system>-<history>.json (gitignored: private histories' text).
"""
import argparse
import importlib.util
import json
import pickle
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from experiments.z2.clock import table  # noqa: E402
from experiments.z2.histories import HISTORIES  # noqa: E402

Z4 = ROOT / "logs" / "z4-run-main"
OUT = Z4 / "store-dumps"
ALL = ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9", "A", "SW", "LAP", "ICE2", "B", "STORY", "NOVEL", "VIDEO", "CIRCUIT", "STUDENT", "DEMAND")
SYSTEMS = ("mem0", "amem", "graphiti")


def snapshot(system, h):
    """The final saved store: the ingest run's for the six people, the search run's for the others."""
    for kind in ("local-z4-ingest", "local-z4-search"):
        d = Z4 / f"{kind}-{system}-{h}" / "instances" / h / "snapshot"
        if (d / "z4-progress.json").exists():
            return d
    raise SystemExit(f"{system} {h}: no complete snapshot")


def turn_times(h):
    """{exchange time as the harness stamped it (UTC isoformat): turn} — lsrep.search_kept's turn_at."""
    originals = json.loads(HISTORIES[h].path("originals").read_text())
    times = [datetime.fromisoformat(t) for t in table(h, originals)["turn_times"]]
    return {when.astimezone(timezone.utc).isoformat(): r["turn_number"] for r, when in zip(originals, times)}


def mem0(d, h):
    at = turn_times(h)
    rows = sqlite3.connect(f"file:{d / 'history.db'}?mode=ro", uri=True).execute(
        "select memory_id, new_memory, event, created_at, updated_at from history order by coalesce(updated_at, created_at)").fetchall()
    out, current, unmapped = [], {}, 0
    for mid, text, event, created, updated in rows:
        turn = at.get(created if event == "ADD" else updated)
        if turn is None:
            unmapped += 1
            continue
        if mid in current:                                   # the version before this event ends here
            current[mid]["removed"] = turn
        if event in ("ADD", "UPDATE"):
            turns = sorted(set((current[mid]["turns"] if mid in current else [])) | {turn})
            rec = dict(id=mid, text=text or "", turns=turns, added=turn, removed=None)
            out.append(rec)
            current[mid] = rec
        elif event == "DELETE":
            current.pop(mid, None)
    return out, dict(events=len(rows), unmapped=unmapped)


def amem(d, h):
    vendor = ROOT / "experiments" / "final" / "baselines" / "vendor" / "amem" / "memory_layer.py"
    spec = importlib.util.spec_from_file_location("amem_memory_layer", vendor)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["amem_memory_layer"] = mod
    spec.loader.exec_module(mod)
    with open(d / "notes.pkl", "rb") as f:
        state = pickle.load(f)
    turn = state["note_turn"]
    out = [dict(id=i, text=n.content or "", turns=[turn[i]], added=turn[i], removed=None) for i, n in state["memories"].items() if i in turn]
    return out, dict(notes=len(state["memories"]), unmapped=len(state["memories"]) - len(out))


def graphiti(d, h):
    import kuzu
    db = kuzu.Database(str(d / "graph.kuzu"), read_only=True)
    c = kuzu.Connection(db)

    def rows(q):
        r, out = c.execute(q), []
        while r.has_next():
            out.append(r.get_next())
        return out
    names = {u: n for u, n in rows("MATCH (e:Episodic) RETURN e.uuid, e.name")}
    out, unmapped = [], 0
    for uuid, fact, eps, valid, invalid in rows("MATCH (e:RelatesToNode_) RETURN e.uuid, e.fact, e.episodes, e.valid_at, e.invalid_at"):
        turns = sorted({int(str(names[u]).removeprefix("turn-")) for u in eps or [] if u in names})
        if not turns:
            unmapped += 1
            continue
        text = (fact or "") + (f" (valid from {valid:%Y-%m-%d})" if valid else "") + (f" (no longer valid from {invalid:%Y-%m-%d})" if invalid else "")
        out.append(dict(id=uuid, text=text, turns=turns, added=min(turns), removed=None))
    return out, dict(edges=len(out) + unmapped, unmapped=unmapped, episodes=len(names))


LOCOMO = ("conv-26", "conv-30", "conv-41", "conv-42", "conv-43", "conv-44", "conv-47", "conv-48", "conv-49", "conv-50")
FINAL = ROOT / "logs" / "final-run-main"


def locomo_mem0(d):
    import shutil
    import tempfile
    work = Path(tempfile.mkdtemp())                          # a copy: the store is never opened in place
    shutil.copytree(d / "qdrant", work / "qdrant")
    rows = sqlite3.connect(str(work / "qdrant" / "collection" / "mem0" / "storage.sqlite")).execute("select point from points").fetchall()
    out = []
    for (blob,) in rows:
        pay = pickle.loads(blob).payload or {}
        out.append(dict(text=pay.get("data") or "", sessions=[pay.get("session")], user=pay.get("user_id")))
    shutil.rmtree(work)
    return out


def locomo_graphiti(d):
    import kuzu
    c = kuzu.Connection(kuzu.Database(str(d / "graph.kuzu"), read_only=True))

    def rows(q):
        r, out = c.execute(q), []
        while r.has_next():
            out.append(r.get_next())
        return out
    names = {u: n for u, n in rows("MATCH (e:Episodic) RETURN e.uuid, e.name")}
    return [dict(text=fact or "", sessions=sorted({names[u] for u in eps or [] if u in names}))
            for fact, eps in rows("MATCH (e:RelatesToNode_) RETURN e.fact, e.episodes")]


def dump_locomo():
    OUT.mkdir(parents=True, exist_ok=True)
    for conv in LOCOMO:
        for system, read in (("mem0", locomo_mem0), ("graphiti", locomo_graphiti)):
            d = FINAL / f"local-baseline-search-{system}-LOCOMO-{conv}" / "instances" / f"LOCOMO-{conv}"
            records = read(d)
            (OUT / f"locomo-{system}-{conv}.json").write_text(json.dumps(dict(system=system, history=f"LOCOMO-{conv}", records=records)) + "\n")
            print(system, conv, len(records), sum(not r["sessions"] or None in r["sessions"] for r in records), "without a session", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--only", default=",".join(SYSTEMS))
    p.add_argument("--histories", default=",".join(ALL))
    p.add_argument("--locomo", action="store_true")
    a = p.parse_args()
    if a.locomo:
        return dump_locomo()
    OUT.mkdir(parents=True, exist_ok=True)
    for system in a.only.split(","):
        for h in a.histories.split(","):
            d = snapshot(system, h)
            records, stats = dict(mem0=mem0, amem=amem, graphiti=graphiti)[system](d, h)
            (OUT / f"{system}-{h}.json").write_text(json.dumps(dict(system=system, history=h, store=str(d.relative_to(ROOT)), stats=stats,
                                                                    records=records)) + "\n")
            print(system, h, len(records), stats, flush=True)


if __name__ == "__main__":
    main()
