"""Does ICE need all its parts on real conversations? ICE's simpler versions read the six people's histories again (2026-12-17).

The parts test of the papers is on one synthetic history (parts.py, S9). Here the versions build up on the six people's saved stores:

  warm_vector     ICE's search by meaning over its own stored exchanges, alone
  add_1_bm25      and search by keywords
  add_2_rerank    and the reranking model: two searches and a reranker. No facts, no fetch rule, no fading, no time search, no standing notes
  live_loo_rerank the whole system as tested, without its reranking model
  full_default    the whole system as tested: the papers' saved prompts, not read again

Evidence found only, no model answers or judges: in the whole memory, in its ten best pieces, and in its first 2,000 tokens (the same order, the best
pieces that fit; not ICE's own 2K reads, which choose again). Each different question once, at the last point it was asked, where most has been read; questions that
have evidence. Each version fills the budget ICE sets itself. The differences are paired, with intervals over questions.

    run_final.py stages parts-real-<h>; about as long as ICE's own reads (add_2_rerank), 6 to 7 h for the six
    uv run --no-sync python experiments/final/parts_real.py --asks      writes the questions (also done by the stage)
    uv run --no-sync python experiments/final/parts_real.py --report    writes experiments/final/results/PARTS_REAL.{json,md}
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.parts import paired  # noqa: E402
from experiments.final.question_mix import side  # noqa: E402

PEOPLE = ("NOVEL", "STUDENT", "DEMAND", "STORY", "CIRCUIT", "VIDEO")                # quickest first
VERSIONS = ("warm_vector", "add_1_bm25", "add_2_rerank", "live_loo_rerank")
MEASURES = ("found", "top10", "first2k")
WHOLE, PLAIN = "full_default", "bare_dated"
NAMES = {WHOLE: "ICE, whole", "warm_vector": "meaning alone", "add_1_bm25": "meaning + keywords", "add_2_rerank": "meaning + keywords + reranker",
         "live_loo_rerank": "ICE without its reranker", PLAIN: "plain vector search (messages)"}


def out_dir(h):
    return U.FINAL / f"local-read-parts-{h}"


def asks_path(h):
    return U.FP / h / "asks-parts.json"


def questions(h):
    """The last time each different question with evidence was asked, as the asks the reads take."""
    occ, last = E.keys(h), {}
    for a in json.loads((U.FP / h / "asks-union.json").read_text()):
        o = occ.get(a["id"])
        if a["kind"] != "question" or o is None or o.get("expected_abstention") or not R.cited(o):
            continue
        if o["family"] not in last or a["checkpoint_turn"] > last[o["family"]]["checkpoint_turn"]:
            last[o["family"]] = a
    return sorted(last.values(), key=lambda a: (a["checkpoint_turn"], a["id"]))


def write_asks(h):
    path = asks_path(h)
    path.write_text(json.dumps(questions(h), indent=1, ensure_ascii=False) + "\n")
    return path


def first_tokens(selected, budget=2000):
    """The pieces that fit in *budget*, taken in their order; one that does not fit is passed over."""
    out, used = [], 0
    for p in selected:
        if used + (n := p.get("tokens") or 0) <= budget:
            out.append(p)
            used += n
    return out


def rows(h):
    """{version: {"h|ask": (found, in ten pieces, in 2,000 tokens, memory tokens)}} on the questions every version has read, and {"h|ask": who said it}."""
    occ, real, got = E.keys(h), U.FINAL / f"local-read-real-{h}", defaultdict(dict)
    sides = {}
    for a in questions(h):
        ask, ev = a["id"], R.cited(occ[a["id"]])
        row = {}
        for c in (WHOLE, PLAIN, *VERSIONS):
            path = unit(real if c in (WHOLE, PLAIN) else out_dir(h), c, ask)
            if path is None:
                break
            sel = json.loads(path.read_text())["stage"].get("selected") or []
            s = E.score([R.source_turns(p) for p in sel], ev)
            small = E.score([R.source_turns(p) for p in first_tokens(sel)], ev)
            row[c] = (s["found"], s["top10"], small["found"], sum(p.get("tokens") or 0 for p in sel))
        else:
            sides[f"{h}|{ask}"] = side(occ[ask])
            for c, v in row.items():
                got[c][f"{h}|{ask}"] = v
    return got, sides


def unit(folder, cond, ask):
    from experiments.z2.read_passes import unit_path
    path = unit_path(folder, cond, ask)
    return path if path.exists() else None


def report():
    data, sides = {}, {}
    for h in PEOPLE:
        data[h], s = rows(h)
        sides.update(s)
    done = [h for h in PEOPLE if data[h]]
    merged = {c: {k: v for h in done for k, v in data[h][c].items()} for c in (WHOLE, PLAIN, *VERSIONS)}
    cuts = {"six people" if len(done) == len(PEOPLE) else "so far: " + ", ".join(done): set(merged[WHOLE])}
    cuts |= {f"about the {x}'s words": {k for k in merged[WHOLE] if sides[k] == x} for x in ("user", "assistant")}
    cuts |= {h: set(data[h][WHOLE]) for h in done}
    res = {}
    for name, keys in cuts.items():
        if not keys:
            continue
        cell = res[name] = dict(questions=len(keys), versions={})
        pick = lambda c, i: {k: merged[c][k][i] for k in keys}
        for c in (WHOLE, *VERSIONS, PLAIN):
            v = {m: round(sum(pick(c, i).values()) / len(keys), 4) for i, m in enumerate(MEASURES)} | dict(tokens=round(sum(pick(c, 3).values()) / len(keys)))
            if c != WHOLE and len(keys) > 1:
                v |= {f"{m}_minus_whole": paired(pick(c, i), pick(WHOLE, i)) for i, m in enumerate(MEASURES)}
            cell["versions"][c] = v
        cell["steps"] = {b: paired(pick(b, 0), pick(a, 0)) for a, b in zip(VERSIONS[:3], VERSIONS[1:3])}
    (U.OUT / "PARTS_REAL.json").write_text(json.dumps(res, indent=1) + "\n")
    iv = lambda t: f"{100 * t['diff']:+.1f} [{100 * t['ci95'][0]:+.1f}, {100 * t['ci95'][1]:+.1f}]" if t and t["ci95"] else "—"
    md = ["# ICE's parts on the six people: evidence found", "", "Written by `experiments/final/parts_real.py --report`; do not edit by hand. Each question once, at its last point.", ""]
    for name, cell in res.items():
        md += [f"## {name} ({cell['questions']} questions)", "", "| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |", "|" + "---|" * 8]
        md += [f"| {NAMES[c]} | {100 * v['found']:.1f} | {100 * v['top10']:.1f} | {100 * v['first2k']:.1f} | {v['tokens']:,} | "
               + " | ".join(iv(v.get(f"{m}_minus_whole")) for m in MEASURES) + " |"
               for c, v in cell["versions"].items()] + [""]
    (U.OUT / "PARTS_REAL.md").write_text("\n".join(md))
    print("\n".join(md))


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--asks", action="store_true")
    p.add_argument("--report", action="store_true")
    args = p.parse_args()
    if args.asks:
        for h in PEOPLE:
            write_asks(h)
            print(h, len(questions(h)))
    if args.report:
        report()


if __name__ == "__main__":
    main()
