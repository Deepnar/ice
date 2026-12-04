"""Mem0, A-Mem and Graphiti at past checkpoints, rebuilt from what Z4 kept (pre-registration revision 38, 2026-12-04).

Z4 kept one store per system and history, overwritten at each session end (lsrep.py's snapshot), so a checkpoint
other than the last cannot be read back. Each store is rebuilt as it stood at checkpoint T from what was kept, with no
model call, and searched by the system's own search (lsrep.py's plugs):

  mem0      the final store minus every memory created after T. Its history holds only additions (every Z4 history,
            checked 2026-12-04), so nothing older was ever changed; Mem0's own delete also unlinks its entity index.
  graphiti  the final graph minus the episodes after T, the facts and entities first made after T (Graphiti stamps each
            with the wall time it was made; episode T+1's start is the cut), a fact's later episodes taken off its list,
            and an end mark set after T taken off (expired_at, with the invalid_at it set). Its search reads facts only.
  amem      replayed from its own log: A-Mem printed every model decision (note analysis and evolution), so its own code
            rebuilds the notes up to T with each logged decision returned in place of the model.

Nothing is used before `verify` shows it: at every FINAL checkpoint with saved searches, the rebuilt store's search
must return FINAL's saved hits (text and source turns, in order). A system that does not match keeps its FINAL asks only.

    .venv/bin/python points.py verify --system amem --history LAP
    .venv/bin/python points.py search --system mem0 --history A --asks ../../../logs/final-fourpoint/A/asks.json \\
        --out ../../../logs/z4-run-main/local-z4-search4p-mem0-A        # then lsrep.py wrap on it, as Z4
"""
import argparse
import ast
import asyncio
import contextlib
import io
import json
import re
import shutil
import sqlite3
import sys
from collections import defaultdict
from datetime import timezone
from pathlib import Path

import lsrep
import run_baseline as B

ROOT = Path(__file__).resolve().parents[3]
Z4 = ROOT / "logs/z4-run-main"
POLICY = "ice-lsrep-points-1"


def instance(system, history):
    return Z4 / f"local-z4-search-{system}-{history}" / "instances" / history


def history_parts(history):
    from experiments.z2.histories import HISTORIES
    originals = json.loads(HISTORIES[history].path("originals").read_text())
    turns, ends = lsrep.exchanges(history, originals)
    turn_at = {when.astimezone(timezone.utc).isoformat(): turn for turn, when, _ in turns}
    return turns, ends, turn_at


# ── Mem0 ──────────────────────────────────────────────────────────────────────

class Mem0Points:
    """The final store, copied; memories created after T deleted through Mem0's own delete, newest point first."""
    order = "down"

    def __init__(self, history, work):
        self.history, self.work = history, work
        _, _, self.turn_at = history_parts(history)
        if work.exists():
            shutil.rmtree(work)
        snap = instance("mem0", history) / "snapshot"
        shutil.copytree(snap, work)
        (work / lsrep.MARK).unlink(missing_ok=True)
        rows = sqlite3.connect(f"file:{work / 'history.db'}?mode=ro", uri=True).execute(
            "select memory_id, event, created_at from history").fetchall()
        if {e for _, e, _ in rows} != {"ADD"}:
            raise SystemExit(f"mem0 {history}: its history holds more than additions; a past store is not its final minus later ones")
        self.made = {m: self.turn_at[c] for m, _, c in rows}
        self.memory = None

    async def open(self):
        self.memory = lsrep.Mem0(self.work)
        self.memory.turn_at = self.turn_at
        await self.memory.setup()

    async def at(self, cp):
        if self.memory is None:
            await self.open()
        for mid, turn in sorted(self.made.items()):
            if turn > cp:
                self.memory.m.delete(mid)
                del self.made[mid]

    async def close(self):
        if self.memory is not None:
            await self.memory.close()


# ── Graphiti ──────────────────────────────────────────────────────────────────

class GraphitiPoints:
    order = "down"

    def __init__(self, history, work):
        self.history, self.work = history, work
        if work.exists():
            shutil.rmtree(work)
        shutil.copytree(instance("graphiti", history) / "snapshot", work)
        (work / lsrep.MARK).unlink(missing_ok=True)
        self.memory = None

    async def open(self):
        self.memory = lsrep.Graphiti(self.work)
        await self.memory.setup()

    async def q(self, query, **params):
        rows, _, _ = await self.memory.g.driver.execute_query(query, **params)
        return rows

    async def at(self, cp):
        if self.memory is None:
            await self.open()
        episodes = await self.q("MATCH (n:Episodic) RETURN n.uuid AS uuid, n.name AS name, n.created_at AS created_at")
        turn_of = {r["uuid"]: lsrep.turn_of(r["name"]) for r in episodes}
        later = sorted(r["created_at"] for r in episodes if lsrep.turn_of(r["name"]) > cp)
        if not later:
            return                                   # the final graph is the store at its last checkpoint
        cut = later[0]                               # episode T+1's start: everything made from then on is later
        edges = await self.q("MATCH (e:RelatesToNode_) RETURN e.uuid AS uuid, e.created_at AS created_at, "
                             "e.expired_at AS expired_at, e.episodes AS episodes")
        for e in edges:
            if e["created_at"] >= cut:
                await self.q("MATCH (e:RelatesToNode_ {uuid: $u}) DETACH DELETE e", u=e["uuid"])
                continue
            kept = [u for u in (e["episodes"] or []) if turn_of.get(u, cp + 1) <= cp]
            if kept != list(e["episodes"] or []):
                await self.q("MATCH (e:RelatesToNode_ {uuid: $u}) SET e.episodes = $k", u=e["uuid"], k=kept)
            if e["expired_at"] is not None and e["expired_at"] >= cut:
                await self.q("MATCH (e:RelatesToNode_ {uuid: $u}) SET e.expired_at = NULL, e.invalid_at = NULL", u=e["uuid"])
        await self.q("MATCH (n:Episodic) WHERE n.created_at >= $c DETACH DELETE n", c=cut)
        await self.q("MATCH (n:Entity) WHERE n.created_at >= $c DETACH DELETE n", c=cut)
        # its keyword index is built again over what is left (lsrep.Graphiti.setup creates the ones the store lacks)
        for r in await self.q("CALL SHOW_INDEXES() RETURN *"):
            if r.get("index_type") == "FTS":
                await self.q(f"CALL DROP_FTS_INDEX('{r['table_name']}', '{r['index_name']}')")
        await self.memory.setup()

    async def close(self):
        if self.memory is not None:
            await self.memory.close()


# ── A-Mem ─────────────────────────────────────────────────────────────────────

def amem_decisions(history):
    """Its logged decisions in order, a resumed run's repeats cut at its snapshot: [[analysis, evolution or None]]."""
    path = Z4 / f"local-z4-search-amem-{history}.log"
    turns, _, _ = history_parts(history)
    per_turn = {t: len(m) for t, _, m in turns}
    stream, current, unparsed = [], None, 0
    for line in open(path, errors="replace"):
        if line.startswith("{") and '"resumed_after"' in line:
            start = json.loads(line)["resumed_after"] or 0
            stream = stream[:sum(n for t, n in per_turn.items() if t <= start)]
            current = stream
        elif current is None:
            continue
        elif line.startswith("analysis {"):
            try:
                stream.append([ast.literal_eval(line[len("analysis "):].strip()), None])
            except (ValueError, SyntaxError):
                unparsed += 1
        elif line.startswith("response_json {"):
            try:
                decision = ast.literal_eval(re.sub(r" <class '\w+'>$", "", line[len("response_json "):].strip()))
            except (ValueError, SyntaxError):
                unparsed += 1
                continue
            if stream and stream[-1][1] is None:
                stream[-1][1] = decision
    if unparsed or len(stream) != sum(per_turn.values()):
        raise SystemExit(f"amem {history}: {len(stream)} logged decisions for {sum(per_turn.values())} notes, {unparsed} unreadable")
    return stream


class AMemPoints:
    order = "up"

    def __init__(self, history, work):
        self.history = history
        self.turns, _, _ = history_parts(history)
        self.stream, self.pos, self.done = amem_decisions(history), [0, 0], 0
        with contextlib.redirect_stdout(io.StringIO()):
            self.memory = lsrep.AMem(None)
        self.memory.m.llm_controller.llm.get_completion = self.logged

    def logged(self, prompt, *a, **k):
        i, step = self.pos
        analysis, evolution = self.stream[i]
        if step == 0:
            self.pos[1] = 1
            return json.dumps(analysis)
        self.pos[0], self.pos[1] = i + 1, 0
        return "not json" if evolution is None else json.dumps(evolution)

    async def at(self, cp):
        for turn, when, msgs in self.turns:
            if self.done < turn <= cp:
                with contextlib.redirect_stdout(io.StringIO()):
                    await self.memory.add(when, f"turn-{turn}", msgs)
        self.done = max(self.done, cp)

    async def close(self):
        return None


POINTS = {"mem0": Mem0Points, "graphiti": GraphitiPoints, "amem": AMemPoints}


async def run(system, history, wanted, out):
    """{checkpoint: [ask]} searched on the store rebuilt at each checkpoint; hits in lsrep.py's form."""
    lsrep.B.LLM_MODEL = lsrep.Z4_MODEL
    rebuilt = POINTS[system](history, out / "work")
    d = out / "instances" / history / "hits"
    d.mkdir(parents=True, exist_ok=True)
    try:
        for cp in sorted(wanted, reverse=rebuilt.order == "down"):
            await rebuilt.at(cp)
            for ask in wanted[cp]:
                pieces = await rebuilt.memory.search(ask["question"])
                B.write_json(d / f"{ask['id']}.json", dict(policy=POLICY, history=history, system=system, ask_id=ask["id"],
                                                           checkpoint=cp, question=ask["question"],
                                                           memories=[p["text"] for p in pieces],
                                                           sources=[p["source_turns"] for p in pieces], rebuilt=True))
    finally:
        await rebuilt.close()
        if (out / "work").exists():
            shutil.rmtree(out / "work")


def verify(system, history, out):
    """Rebuilt at every FINAL checkpoint with saved searches: the same hits, text and sources, in order?"""
    saved = defaultdict(list)
    for p in sorted((instance(system, history) / "hits").glob("*.json")):
        h = json.loads(p.read_text())
        if "failed" not in h:
            saved[int(h["checkpoint"])].append(h)
    wanted = {cp: [dict(id=h["ask_id"], question=h["question"]) for h in hs] for cp, hs in saved.items()}
    asyncio.run(run(system, history, wanted, out))
    same = pieces = same_pieces = 0
    differ = []
    for cp, hs in saved.items():
        for h in hs:
            got = json.loads((out / "instances" / history / "hits" / f"{h['ask_id']}.json").read_text())
            ok = got["memories"] == h["memories"] and got["sources"] == h["sources"]
            same += ok
            pieces += len(h["memories"])
            same_pieces += sum(a == b for a, b in zip(got["memories"], h["memories"]))
            if not ok:
                differ.append(h["ask_id"])
    n = sum(len(v) for v in saved.values())
    report = dict(policy=POLICY, system=system, history=history, searches=n, identical_searches=same,
                  pieces=pieces, identical_pieces=same_pieces, differ=differ[:20])
    B.write_json(out / "verify.json", report)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="phase", required=True)
    for phase in ("verify", "search"):
        p = sub.add_parser(phase)
        p.add_argument("--system", choices=sorted(POINTS), required=True)
        p.add_argument("--history", required=True)
        p.add_argument("--out", type=Path, required=True)
        if phase == "search":
            p.add_argument("--asks", type=Path, required=True, help="the four points' released asks")
    args = parser.parse_args()
    if not args.out.resolve().is_relative_to((ROOT / "logs").resolve()):
        raise ValueError("searches of private histories stay under logs/")
    if args.phase == "verify":
        print(json.dumps(verify(args.system, args.history, args.out)))
        return 0
    wanted = defaultdict(list)
    for ask in json.loads(args.asks.read_text()):
        if ask.get("kind", "question") in ("question", "control"):
            wanted[int(ask["checkpoint_turn"])].append(ask)
    asyncio.run(run(args.system, args.history, wanted, args.out))
    B.write_json(args.out / "instances" / args.history / "done.json",
                 dict(policy=POLICY, system=args.system, history=args.history, rebuilt=True,
                      questions=sum(len(v) for v in wanted.values()), checkpoints=len(wanted)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
