"""Does plain vector search close the gap to ICE when it stores whole exchanges, cuts long replies, or reranks? Evidence only (2026-12-16).

Two reviewers of papers 2 and 3 asked it: the baseline keeps each message alone and does not rerank, ICE keeps a message with its reply and does. No model
answers or judges here. Every search gets the question, ICE's embedding model, the dates, the recent turns and the token budget the saved baseline had;
only the stored piece and the order change.

  piece   message   each message alone, whole (the papers' plain vector search)
          exchange  a user message with its reply, one piece, embedded in ICE's own form
          window    messages cut into 400-word windows, a quarter overlapping (development's next best after whole messages)
  order   cosine, or the 100 nearest reranked by ICE's reranking model with ICE's instruction (real histories; whole exchanges and messages). A standard
          two-stage search; ICE itself reranks up to 256 candidates
  budget  the baseline's own at that question, and 2,000 tokens

Measured on every question of the papers' tables that has evidence: the cited turns reached (the papers' "evidence found"), the cited messages themselves,
and the words the keys quote. CONTROL: "message, cosine" must reproduce the saved baseline (its evidence found within one point or two questions, and 90 % of its
pieces: batching moves a score by up to 0.004, which reorders pieces at the budget's edge), else the script stops. The saved baseline chose its pieces
without dates and dropped what no longer fitted once they were printed, so part of its budget stays empty on long messages; the control does the same, every
other row fills the whole budget, which can only help plain vector search.

    run_final.py stages search-unit-<h> and search-rerank-<h>; by hand: search_unit.py [--only STORY,S1] [--rerank], resumable
    uv run --no-sync python experiments/final/search_unit.py --report                       writes experiments/final/results/SEARCH_UNIT.{json,md}
"""
import argparse
import functools
import hashlib
import json
import sys
import time
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import breakdowns as B  # noqa: E402
from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.question_mix import side  # noqa: E402

OUT = U.FINAL / "search-unit"
PIECES, RERANKED, WINDOW, CANDIDATES, SMALL = ("message", "exchange", "window"), ("exchange", "message"), 400, 100, 2000
BOTH = ("user", "assistant")


@dataclass(frozen=True)
class Piece:
    turn: int
    roles: tuple
    start: int
    end: int
    text: str                                       # embedded and reranked
    plain: str                                      # what the prompt would hold
    date: str                                       # printed in front of it

    @property
    def shown(self):
        return self.date + self.plain


def pieces_of(turns, stamp, kind):
    from experiments.v3_repair.bare_vector import Chunk, chunk_turns
    if kind == "exchange":
        return [Piece(t["turn_number"], BOTH, 0, 0, x := f"User: {t['prompt']}\nAssistant: {t['response']}", f"[turn {t['turn_number']}] {x}", stamp[t["turn_number"]]) for t in turns]
    return [Piece(c.turn, (c.role,), c.start, c.end, c.text, Chunk(c.turn, c.role, c.start, c.end, c.text).render(), stamp[c.turn])
            for c in chunk_turns(turns, None if kind == "message" else WINDOW)]


def pack(order, budget, cost):
    """The baseline's own packing (bare_vector.select): no overlap within a message, skip what does not fit, go on."""
    chosen, used = [], 0
    for p in order:
        if any(c.turn == p.turn and c.roles == p.roles and c.start < p.end and p.start < c.end for c in chosen):
            continue
        if used + cost(p) <= budget:
            chosen.append(p)
            used += cost(p)
    return chosen, used


def saved_baseline(h):
    """{ask: unit} of the dated vector search the papers report."""
    out = {}
    for units, cond in E.selections(h)["vector"]:
        for path in (units / "units" / cond).glob("*.json"):
            u = json.loads(path.read_text())
            out.setdefault(u["ask"]["id"], u)
    return out


def recent_turns(unit):
    """How many turns the prompt shows anyway: its assistant messages, less the one that answers the memory block."""
    messages = unit["stage"]["prompt_messages"][:-1]
    return sum(m["role"] == "assistant" for m in messages) - bool(unit["stage"]["selected"])


def found(chosen, o):
    cites = [c for c in o["reference"]["citations"] if c.get("turn") is not None]
    want = {(int(c["turn"]), c["role"]) for c in cites}
    got = {(p.turn, r) for p in chosen for r in p.roles}
    turns = {t for t, _ in want}
    out = dict(turn=len(turns & {t for t, _ in got}) / len(turns), message=len(want & got) / len(want), pieces=len(chosen))
    quotes = [B.words(c["quote"]) for c in cites if c.get("quote")]
    if quotes:
        text = B.words(" \n ".join(p.text for p in chosen))
        out["words"] = sum(q in text for q in quotes) / len(quotes)
    return out


def run(h, rerank):
    from experiments.z2 import clock
    from experiments.z2.ledger import load_history
    from experiments.z2.read_passes import encode_backing_off
    from experiments.v3_repair.bare_vector import Index
    from src.memory import tokens
    from src.memory.embedder import get_embedder
    import numpy as np
    path, scores_path = OUT / f"{h}.json", OUT / f"{h}-scores.json"
    done = json.loads(path.read_text()) if path.exists() else {}
    scores = json.loads(scores_path.read_text()) if scores_path.exists() else {}
    turns, occ, saved = load_history(h), E.keys(h), saved_baseline(h)
    ice = ["\n".join(m["content"] for m in json.loads(p.read_text())["stage"]["prompt_messages"])
           for u, c in E.selections(h)["ICE"] for p in (u / "units" / c).glob("*.json")]
    from experiments.final.dated_baselines import stamps
    stamp = stamps(clock.table(h, turns)["turn_times"], ice)
    asks = sorted(a for a in saved if a in occ and R.cited(occ[a]) and not occ[a].get("expected_abstention"))
    def encode(texts):                                                # equal lengths together: the same vectors, less padding
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        out = [None] * len(texts)
        for i, v in zip(order, encode_backing_off(get_embedder(), [texts[i] for i in order])):
            out[i] = v
        return out

    index, cache, sha = Index(encode), OUT / f"{h}-vectors.npz", lambda x: hashlib.sha256(x.encode()).hexdigest()
    kept = dict(np.load(cache)) if cache.exists() else {}
    count = functools.lru_cache(maxsize=None)(tokens.count)
    cost = lambda p: count(p.shown)
    kinds = {k: pieces_of(turns, stamp, k) for k in PIECES}
    texts = {p.text for ps in kinds.values() for p in ps} | {saved[a]["ask"]["question"] for a in asks}
    if kept:
        row = {s: i for i, s in enumerate(kept["sha"].tolist())}
        index.vectors.update({x: kept["vectors"][row[sha(x)]] for x in texts if sha(x) in row})
    matrix = {k: index.vector([p.text for p in ps]) for k, ps in kinds.items()}
    if len(index.vectors) > (len(kept["sha"]) if kept else 0):
        index.vector([saved[a]["ask"]["question"] for a in asks])
        np.savez(cache, sha=np.array([sha(x) for x in index.vectors]), vectors=np.stack(list(index.vectors.values())))
    key = lambda q, k, p: hashlib.sha256(f"{q}|{k}|{p.turn}|{p.roles}|{p.start}".encode()).hexdigest()[:20]
    same, started, plan, again = [0, 0], time.time(), {}, []
    for a in asks:
        o, u = occ[a], saved[a]
        last = u["checkpoint"] - recent_turns(u)                     # the newest turn the prompt does not show anyway
        q, budget = u["ask"]["question"], u["stage"]["retrieval_budget"]
        vec = index.vector([q])[0]
        for k, ps in kinds.items():
            mine = [i for i, p in enumerate(ps) if p.turn <= last]
            sims = matrix[k][mine] @ vec
            order = [ps[mine[j]] for j in sorted(range(len(mine)), key=lambda j: (-float(sims[j]), ps[mine[j]].turn, ps[mine[j]].roles != ("assistant",), ps[mine[j]].start))]
            plan[(a, k)] = (q, order[:CANDIDATES])
            for name, b in (("own", budget), ("2K", min(SMALL, budget))):
                chosen, used = pack(order, b, cost)
                done.setdefault(a, {})[f"{k}, cosine, {name}"] = dict(found(chosen, o), tokens=used)
                if k == "message" and name == "own":
                    was = {(p["turn"], p["role"]) for p in u["stage"]["selected"]}
                    rebuilt = pack(pack(order, b, lambda p: count(p.plain))[0], b, cost)[0]
                    now, ev = {(p.turn, p.roles[0]) for p in rebuilt}, R.cited(o)
                    again.append((len(ev & {t for t, _ in was}) / len(ev), len(ev & {t for t, _ in now}) / len(ev)))
                    done[a]["saved baseline"] = dict(turn=again[-1][0])
                    same[0] += len(was & now)
                    same[1] += len(was | now)
    print(f"{h}: {len(asks)} questions, {time.time() - started:.0f}s; control: {100 * same[0] / max(1, same[1]):.2f} % of pieces the same as the saved baseline, "
          f"evidence found {100 * sum(x for x, _ in again) / len(again):.2f} there, {100 * sum(y for _, y in again) / len(again):.2f} rebuilt", flush=True)
    if same[0] < 0.90 * same[1] or abs(sum(x - y for x, y in again)) > max(2, 0.01 * len(again)):
        raise SystemExit(f"{h}: the saved baseline is not reproduced")
    path.write_text(json.dumps(done))
    plan = {(a, k): v for k in RERANKED for (a, kind), v in plan.items() if kind == k}
    (OUT / f"{h}-pairs.json").write_text(json.dumps(len({key(q, k, p) for (_, k), (q, order) in plan.items() for p in order})))
    if not rerank:
        return
    from src.retrieval.reranker import score_pairs
    need = defaultdict(dict)
    for (a, k), (q, order) in plan.items():
        for p in order:
            if key(q, k, p) not in scores:
                need[q][key(q, k, p)] = p.text
    total, at, began = sum(map(len, need.values())), 0, time.time()
    for n, (q, texts) in enumerate(need.items(), 1):
        for s, v in zip(texts, score_pairs([(q, t) for t in texts.values()])):
            scores[s] = v
        at += len(texts)
        if n % 10 == 0 or n == len(need):
            scores_path.write_text(json.dumps(scores))
            rate = at / (time.time() - began)
            print(f"{h}: reranked {at:,} of {total:,} pairs, {rate:.0f} a second, {(total - at) / rate / 60:.0f} min left", flush=True)
    for (a, k), (q, order) in plan.items():
        ranked = sorted(order, key=lambda p: -(scores[key(q, k, p)] if scores[key(q, k, p)] is not None else -1e9))
        budget = saved[a]["stage"]["retrieval_budget"]
        for name, b in (("own", budget), ("2K", min(SMALL, budget))):
            chosen, used = pack(ranked, b, cost)
            done[a][f"{k}, reranked, {name}"] = dict(found(chosen, occ[a]), tokens=used)
    path.write_text(json.dumps(done))


def report():
    suites = {"six people": U.REAL, "private": U.PRIVATE, "real": U.REAL + U.PRIVATE, "synthetic": U.SYNTHETIC}
    rows, sides = defaultdict(dict), {}
    for h in (*U.REAL, *U.PRIVATE, *U.SYNTHETIC):
        path = OUT / f"{h}.json"
        if not path.exists():
            continue
        occ, places = E.keys(h), E.selections(h)
        for a, by in json.loads(path.read_text()).items():
            k = f"{h}|{a}"
            rows[k], sides[k] = dict(by), side(occ[a])
            quotes = [B.words(c["quote"]) for c in occ[a]["reference"]["citations"] if c.get("turn") is not None and c.get("quote")]
            for name in ("ICE", "ICE 2K"):
                sel = B.selection(places[name], a)
                if sel is None:
                    continue
                ev, got = R.cited(occ[a]), set().union(*[R.source_turns(p) for p in sel]) if sel else set()
                text = B.words(" \n ".join(p.get("text") or "" for p in sel))
                rows[k][name] = dict(turn=len(ev & got) / len(ev), pieces=len(sel), tokens=sum(p.get("tokens") or 0 for p in sel),
                                     **({"words": sum(q in text for q in quotes) / len(quotes)} if quotes else {}))
    out = {}
    for s, hs in suites.items():
        mine = [r for k, r in rows.items() if k.split("|")[0] in hs]
        # only the searches this suite has (the synthetic histories were not reranked), so a missing search never empties a suite
        names = sorted((n for n in {n for r in mine for n in r} if sum(n in r for r in mine) >= 0.98 * len(mine)),
                       key=lambda n: (n.endswith("2K"), not n.startswith("ICE"), n))
        for part in ("all", "user", "assistant"):
            keys = [k for k in rows if k.split("|")[0] in hs and (part == "all" or sides[k] == part) and all(n in rows[k] for n in names)]
            if not keys:
                continue
            cell = out.setdefault(s, {}).setdefault(part, dict(questions=len(keys)))
            for n in names:
                base = "ICE 2K" if n.endswith("2K") else "ICE"
                r = dict()
                for m in ("turn", "message", "words"):
                    have = [k for k in keys if m in rows[k][n]]
                    if not have:
                        continue
                    r[m] = round(sum(rows[k][n][m] for k in have) / len(have), 4)
                    if n != base and m in rows[have[0]][base]:
                        fams = defaultdict(list)
                        for k in have:
                            fams[U.family(k)].append(rows[k][base][m] - rows[k][n][m])
                        avg = lambda g: sum(map(sum, g)) / sum(map(len, g))
                        r[f"ICE minus it, {m}"] = dict(diff=round(avg(list(fams.values())), 4), ci95=U.boot(fams, avg))
                r["whole"] = round(sum(rows[k][n]["turn"] == 1 for k in keys) / len(keys), 4)
                if all("pieces" in rows[k][n] for k in keys):                 # the saved baseline's row holds its evidence only
                    r["pieces"] = sorted(rows[k][n]["pieces"] for k in keys)[len(keys) // 2]
                    r["tokens"] = round(sum(rows[k][n]["tokens"] for k in keys) / len(keys))
                cell[n] = r
    (U.OUT / "SEARCH_UNIT.json").write_text(json.dumps(out, indent=1) + "\n")
    pc = lambda x: "—" if x is None else f"{100 * x:.1f}"
    md = ["# What plain vector search finds with another piece or a reranker", "", "Written by `experiments/final/search_unit.py --report`; do not edit by hand. Evidence only: no model answers or judges.", ""]
    for s, parts in out.items():
        for part, cell in parts.items():
            md += [f"## {s}, {'every question with evidence' if part == 'all' else 'the ' + part + chr(39) + 's words'} ({cell['questions']})", "",
                   "| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |", "|" + "---|" * 8]
            for n, r in cell.items():
                if n != "questions":
                    d = r.get("ICE minus it, words")
                    md.append(f"| {n} | {pc(r['turn'])} | {pc(r.get('message'))} | {pc(r.get('words'))} | {pc(r['whole'])} | {r.get('pieces', '—')} | {format(r['tokens'], ',') if 'tokens' in r else '—'} | "
                              + (f"{100 * d['diff']:+.1f} [{100 * d['ci95'][0]:+.1f}, {100 * d['ci95'][1]:+.1f}]" if d else "—") + " |")
            md.append("")
    (U.OUT / "SEARCH_UNIT.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--only")
    p.add_argument("--rerank", action="store_true")
    p.add_argument("--report", action="store_true")
    args = p.parse_args()
    if args.report:
        return report()
    OUT.mkdir(parents=True, exist_ok=True)
    for h in args.only.split(",") if args.only else (*U.REAL, *U.PRIVATE, *U.SYNTHETIC):
        run(h, args.rerank)


if __name__ == "__main__":
    main()
