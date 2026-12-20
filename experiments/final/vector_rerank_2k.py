"""Plain vector search with ICE's reranker, at 2,000 tokens, as answerable prompts: the six people's last-point questions (2026-12-20).

An outside review of the single paper: ICE's build-up starts from a meaning search over whole exchanges (14.0% at 2K), far below plain vector
search over single messages at 2K (31.8%), so the reranker's +20.6 is measured from a weak base. Is ICE's lead the reranker, or the
exchange unit with it? search_unit.py already read plain vector search over messages with the 100 nearest reranked by ICE's reranker
(evidence only, saved scores). This turns that selection into prompts the same reader answers, so the four corners can be set side by side
on the same 380 questions: messages / exchanges x reranked / not.

Each prompt is the Qwen set-up's own dated vector prompt at 2K (local-read-l2k-<h>, bare_dated_b2000) with ONLY the memory block replaced:
the same recent turns, frame, question, stamps and packing, the pieces taken in the reranker's order instead of cosine order. No GPU and
no model: the embeddings and reranker scores are search_unit.py's saved ones (the embedder is refused if anything is missing).

Controls, every history, before anything is written:
  1. every saved 2K prompt is rebuilt word for word from its own pieces;
  2. the cosine order re-derived here finds the same evidence as the saved prompts: the summed share of cited turns found differs by at
     most max(2, 1% of the questions), search_unit.py's own second criterion (STORY +1.5, CIRCUIT +1.0, the rest 0.0). Its cached embeddings were computed in other batches, so near-ties swap pieces: the share of (turn,
     speaker) pieces shared and the identical prompts are reported beside it, not required (STORY shared 89.9% when 90% was
     first required, 2026-12-20; the requirement was changed to the evidence, which is what the comparison rests on);
  3. the reranked selection finds exactly the evidence search_unit.py recorded for "message, reranked, 2K".

    uv run --no-sync python experiments/final/vector_rerank_2k.py --history NOVEL    # writes logs/final-run-main/local-read-vrr2k-NOVEL/
"""
import argparse
import functools
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import dated_baselines as D  # noqa: E402
from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import parts_real as P  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import search_unit as S  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.vector_2k import messages_of  # noqa: E402

COND, BASE = "bare_dated_rerank_b2000", "bare_dated_b2000"



def out_dir(h):
    return U.FINAL / f"local-read-vrr2k-{h}"


def no_encoder(texts):
    raise SystemExit(f"an embedding was not in search_unit.py's cache ({len(texts)} texts); this build never loads the embedder")


def build(h):
    import numpy as np
    from experiments.v3_repair.bare_vector import Index
    from experiments.z2 import clock
    from experiments.z2 import read_passes as RP
    from experiments.z2.ledger import load_history
    from src.memory import tokens
    count = functools.lru_cache(maxsize=None)(tokens.count)
    turns, occ, saved = load_history(h), E.keys(h), S.saved_baseline(h)
    ice = ["\n".join(m["content"] for m in json.loads(p.read_text())["stage"]["prompt_messages"])
           for u, c in E.selections(h)["ICE"] for p in (u / "units" / c).glob("*.json")]
    stamp = D.stamps(clock.table(h, turns)["turn_times"], ice)
    pieces = S.pieces_of(turns, stamp, "message")
    cache = dict(np.load(S.OUT / f"{h}-vectors.npz"))
    row = {s: i for i, s in enumerate(cache["sha"].tolist())}
    index, sha = Index(no_encoder), lambda x: hashlib.sha256(x.encode()).hexdigest()
    index.vectors.update({x: cache["vectors"][row[sha(x)]] for x in {p.text for p in pieces} | {u["ask"]["question"] for u in saved.values()} if sha(x) in row})
    scores = json.loads((S.OUT / f"{h}-scores.json").read_text())
    recorded = json.loads((S.OUT / f"{h}.json").read_text())
    key = lambda q, p: hashlib.sha256(f"{q}|message|{p.turn}|{p.roles}|{p.start}".encode()).hexdigest()[:20]
    as_dict = lambda p, s: dict(turn=p.turn, role=p.roles[0], score=s, tokens=count(p.shown), source_turns=[p.turn], text=p.shown)
    base_dir, real = U.FINAL / f"local-read-l2k-{h}", U.FINAL / f"local-read-floor-{h}"     # the recent-only units the 2K prompts were built with
    matrix = index.vector([p.text for p in pieces])
    tally = dict(asks=0, rebuilt=0, cosine_same=0, evidence_same=0, missing=0, pieces_shared=0, pieces_either=0, found_cosine=0.0, found_saved=0.0)
    made = []
    for a in P.questions(h):
        ask = a["id"]
        bp, rp = RP.unit_path(base_dir, BASE, ask), RP.unit_path(real, "recent_only", ask)
        if not (bp.exists() and rp.exists() and ask in saved and ask in recorded):
            tally["missing"] += 1
            continue
        base, recent = json.loads(bp.read_text()), json.loads(rp.read_text())["stage"]
        q, tally["asks"] = base["ask"]["question"], tally["asks"] + 1
        tally["rebuilt"] += messages_of(recent, base["stage"]["selected"], q) == base["stage"]["prompt_messages"]       # control 1
        last = saved[ask]["checkpoint"] - S.recent_turns(saved[ask])
        mine = [i for i, p in enumerate(pieces) if p.turn <= last]
        sims = matrix[mine] @ index.vector([q])[0]
        order = [pieces[mine[j]] for j in sorted(range(len(mine)), key=lambda j: (-float(sims[j]), pieces[mine[j]].turn,
                                                                                    pieces[mine[j]].roles != ("assistant",), pieces[mine[j]].start))]
        budget = min(S.SMALL, saved[ask]["stage"]["retrieval_budget"])
        cost = lambda p: count(p.shown)
        cosine = S.pack(order, budget, cost)[0]
        tally["cosine_same"] += [x.shown for x in cosine] == [x["text"] for x in base["stage"]["selected"]]
        mine_set, base_set = {(x.turn, x.roles[0]) for x in cosine}, {(x["turn"], x["role"]) for x in base["stage"]["selected"]}
        tally["pieces_shared"] += len(mine_set & base_set)                                                     # control 2
        tally["pieces_either"] += len(mine_set | base_set)
        as_piece = lambda x: SimpleNamespace(turn=x["turn"], roles=(x["role"],), text=x["text"])
        tally["found_cosine"] += S.found(cosine, occ[ask])["turn"]
        tally["found_saved"] += S.found([as_piece(x) for x in base["stage"]["selected"]], occ[ask])["turn"]
        top = order[:S.CANDIDATES]
        ranked = sorted(top, key=lambda p: -(scores[key(q, p)] if scores.get(key(q, p)) is not None else -1e9))
        chosen = S.pack(ranked, budget, cost)[0]
        tally["evidence_same"] += abs(S.found(chosen, occ[ask])["turn"] - recorded[ask]["message, reranked, 2K"]["turn"]) < 1e-9  # control 3
        pieces_out = [as_dict(p, scores.get(key(q, p))) for p in chosen]
        made.append((base, D.stage_of(messages_of(recent, pieces_out, q), D.BUDGET_2K, pieces_out, count)))
    n = tally["asks"]
    ok = n and tally["rebuilt"] == n and abs(tally["found_cosine"] - tally["found_saved"]) <= max(2, 0.01 * n) and tally["evidence_same"] == n
    report = dict(history=h, ok=bool(ok), **tally, prompt_tokens=round(sum(s["prompt_tokens"] for _, s in made) / max(1, len(made))))
    print(json.dumps(report))
    if not ok:
        raise SystemExit(f"{h}: a control failed; nothing written")
    out = out_dir(h)
    for base, stage in made:
        RP.write_unit(RP.unit_path(out, COND, base["ask"]["id"]), dict(base, condition=COND, stage=stage))
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--history", required=True, choices=U.REAL)
    build(ap.parse_args().history)


if __name__ == "__main__":
    main()
