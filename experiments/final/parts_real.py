"""Does ICE need all its parts on real conversations? ICE's simpler versions read the six people's histories again (2026-12-17).

The parts test of the papers is on one synthetic history (parts.py, S9). Here the versions build up on the six people's saved stores:

  warm_vector     ICE's search by meaning over its own stored exchanges, ordered by the reranking model (arm vector_only: the other legs off, reranker on; TRAPS 185)
  add_1_bm25      and search by keywords, fused, with the reranking model OFF (group 2 of the build-up order)
  add_2_rerank    and the reranking model: two searches and a reranker. No facts, no fetch rule, no fading, no time search, no standing notes
  live_loo_rerank the whole system as tested, without its reranking model (which also loses the rescue of held-back questions, TRAPS #183)
  live_loo_rerank_fetch  the same with memory always fetched: the reranker's ranking alone. Read only where live_loo_rerank came back
                  empty, and on CHECKS others to show it reads the same there (run_final.py stages parts-fix-<h>, 2026-12-19)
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
FIX, LOO, CHECKS = "live_loo_rerank_fetch", "live_loo_rerank", 3
WHOLE, PLAIN = "full_default", "bare_dated"
# Read after paper 2's first review (2026-12-19; run_final.py stages parts-meaning-<h>, parts-addone-<h>). Reported where read for every
# question; meaning_fetch is not read here: warm_vector's fetch decision said yes on all 380 questions, so it reads the same.
MEANING = ("meaning_norerank_fetch",)
ADD_ONE = ("add_3_codex", "base_plus_gate", "base_plus_temporal", "base_plus_maintenance", "full")
MORE = (*MEANING, *ADD_ONE)
# Real 2,000-token reads (review 2, 2026-12-19): "in 2,000 tokens" is a cut of each version's full selection, and ICE at a real 2K budget swaps
# a long exchange that does not fit for its summary instead of dropping it, so the cut understates ICE (380 questions: cut 43.3, real 56.7).
# Plain vector search's cut equals its real 2K read (29.8, 29.8). These are FINAL's saved 2K reads; their "found" is the real 2K figure.
REAL2K = {"full_b2000": "local-read-2kr-{}", "bare_dated_b2000": "local-read-dated-{}"}
MEANING_NAMES = {"meaning_fetch": "meaning, reranked, always fetched", "meaning_norerank_fetch": "meaning, not reranked, always fetched"}
NAMES = {WHOLE: "ICE, whole", "warm_vector": "meaning, reranked", "add_1_bm25": "meaning + keywords, not reranked", "add_2_rerank": "meaning + keywords + reranker",
         "live_loo_rerank": "ICE without its reranker (and so without its rescue)", FIX: "ICE without its reranker, memory always fetched", PLAIN: "plain vector search (messages)",
         **MEANING_NAMES,
         "add_3_codex": "meaning + keywords, reranked, + facts", "base_plus_gate": "meaning + keywords, reranked, + fetch decision",
         "base_plus_temporal": "meaning + keywords, reranked, + time search", "base_plus_maintenance": "meaning + keywords, reranked, + standing notes and merges",
         "full": "ICE, whole, without fading", "full_b2000": "ICE, whole, a real 2,000-token read", "bare_dated_b2000": "plain vector search, a real 2,000-token read"}


def out_dir(h):
    return U.FINAL / f"parts-real-{h}"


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


def fix_path(h):
    return U.FP / h / "asks-parts-fix.json"


def selected(path):
    return json.loads(path.read_text())["stage"].get("selected") or []


def switched_off_empty(folder, asks):
    """(questions the reranker-off version returned nothing on, questions it read): TRAPS 183's held-back rescue."""
    read = [p for a in asks if (p := unit(folder, LOO, a["id"]))]
    return sum(not selected(p) for p in read), len(read)


def fix_questions(asks, folder):
    """The asks live_loo_rerank returned nothing on, and the first CHECKS it returned something on."""
    empty = [a for a in asks if (p := unit(folder, LOO, a["id"])) and not selected(p)]
    full = [a for a in asks if (p := unit(folder, LOO, a["id"])) and selected(p)][:CHECKS]
    return sorted(empty + full, key=lambda a: (a["checkpoint_turn"], a["id"]))


def fixed_unit(folder, ask):
    """live_loo_rerank_fetch's read: its own where it was read, else live_loo_rerank's where that fetched memory (the same read)."""
    if p := unit(folder, FIX, ask):
        return p
    p = unit(folder, LOO, ask)
    return p if p and selected(p) else None


def fix_check(folder, asks):
    """(identical, compared) over the asks where live_loo_rerank fetched memory and live_loo_rerank_fetch was read too."""
    same = n = 0
    for a in asks:
        f, lo = unit(folder, FIX, a["id"]), unit(folder, LOO, a["id"])
        if f and lo and selected(lo):
            n += 1
            same += [x.get("text") for x in selected(f)] == [x.get("text") for x in selected(lo)]
    return same, n


def write_fix_asks(path, asks, folder):
    path.write_text(json.dumps(fix_questions(asks, folder), indent=1, ensure_ascii=False) + "\n")
    return path


def write_asks(h):
    path = asks_path(h)
    path.write_text(json.dumps(questions(h), indent=1, ensure_ascii=False) + "\n")
    return path


CURVE = (500, 1000, 4000, 8000, 16000)   # found in the first N tokens, the same greedy packing (review 1: budget as an axis)


def first_tokens(selected, budget=2000):
    """The pieces that fit in *budget*, taken in their order; one that does not fit is passed over."""
    out, used = [], 0
    for p in selected:
        if used + (n := p.get("tokens") or 0) <= budget:
            out.append(p)
            used += n
    return out


def measure(sel, ev):
    """(found, in ten pieces, in 2,000 tokens, memory tokens, found in the first CURVE tokens...) of one selection."""
    s = E.score([R.source_turns(p) for p in sel], ev)
    small = E.score([R.source_turns(p) for p in first_tokens(sel)], ev)
    return (s["found"], s["top10"], small["found"], sum(p.get("tokens") or 0 for p in sel),
            *(E.score([R.source_turns(p) for p in first_tokens(sel, b)], ev)["found"] for b in CURVE))


def read_more(row, folder, ask, ev, versions):
    """The versions read after the first parts reads: added to *row* where read, never a reason to drop a question."""
    for c in versions:
        if (path := unit(folder, c, ask)) is not None:
            row[c] = measure(json.loads(path.read_text())["stage"].get("selected") or [], ev)


def merge_more(merged, parts, versions):
    """Add to *merged* the later versions read for every question of every part; returns their names."""
    more = [c for c in versions if all(k in d.get(c, {}) for d in parts for k in d[WHOLE])]
    merged |= {c: {k: v for d in parts for k, v in d[c].items()} for c in more}
    return more


def compare_more(cell, pick, more, n):
    """One part added to the small version, the 2 x 2 of meaning / meaning + keywords, reranked or not, and plain vector search minus whole ICE
    in real 2,000-token reads, all paired."""
    if n < 2:
        return
    if {"full_b2000", "bare_dated_b2000"} <= set(more):
        cell["real2k_plain_minus_whole"] = paired(pick("bare_dated_b2000", 0), pick("full_b2000", 0))
    added = {c: {m: paired(pick(c, i), pick("add_2_rerank", i)) for i, m in enumerate(MEASURES)} for c in more if c in ADD_ONE}
    if added:
        cell["added"] = added
    if "meaning_norerank_fetch" in more:
        reranked = "meaning_fetch" if "meaning_fetch" in more else "warm_vector"
        cell["reranker_on_meaning"] = {m: paired(pick(reranked, i), pick("meaning_norerank_fetch", i)) for i, m in enumerate(MEASURES)}
        cell["keywords_without_reranker"] = {m: paired(pick("add_1_bm25", i), pick("meaning_norerank_fetch", i)) for i, m in enumerate(MEASURES)}
        cell["keywords_with_reranker"] = {m: paired(pick("add_2_rerank", i), pick(reranked, i)) for i, m in enumerate(MEASURES)}


def more_md(cell, iv):
    pairs = [(f"{NAMES[c]}, minus meaning + keywords, reranked", t) for c, t in cell.get("added", {}).items()]
    pairs += [(label, cell[k]) for k, label in (("reranker_on_meaning", "meaning: reranked minus not reranked"),
                                                ("keywords_without_reranker", "not reranked: meaning + keywords minus meaning"),
                                                ("keywords_with_reranker", "reranked: meaning + keywords minus meaning")) if k in cell]
    if "real2k_plain_minus_whole" in cell:
        t = cell["real2k_plain_minus_whole"]
        pairs.append(("real 2,000-token reads: plain vector search minus whole ICE (found)", {m: (t if m == "found" else None) for m in MEASURES}))
    if not pairs:
        return []
    return ["| comparison | found | in ten pieces | in 2,000 tokens |", "|---|---|---|---|"] + \
        [f"| {label} | " + " | ".join(iv(t[m]) for m in MEASURES) + " |" for label, t in pairs] + [""]


def rows(h):
    """{version: {"h|ask": (found, in ten pieces, in 2,000 tokens, memory tokens)}} on the questions every version has read, and {"h|ask": who said it}."""
    occ, real, got = E.keys(h), U.FINAL / f"local-read-real-{h}", defaultdict(dict)
    sides = {}
    for a in questions(h):
        ask, ev = a["id"], R.cited(occ[a["id"]])
        row = {}
        for c in (WHOLE, PLAIN, *VERSIONS, FIX):
            path = fixed_unit(out_dir(h), ask) if c == FIX else unit(real if c in (WHOLE, PLAIN) else out_dir(h), c, ask)
            if path is None:
                break
            row[c] = measure(json.loads(path.read_text())["stage"].get("selected") or [], ev)
        else:
            read_more(row, out_dir(h), ask, ev, MORE)
            for c, folder in REAL2K.items():
                read_more(row, U.FINAL / folder.format(h), ask, ev, (c,))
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
    merged = {c: {k: v for h in done for k, v in data[h][c].items()} for c in (WHOLE, PLAIN, *VERSIONS, FIX)}
    more = merge_more(merged, [data[h] for h in done], (*MORE, *REAL2K))
    cuts = {"six people" if len(done) == len(PEOPLE) else "so far: " + ", ".join(done): set(merged[WHOLE])}
    cuts |= {f"about the {x}'s words": {k for k in merged[WHOLE] if sides[k] == x} for x in ("user", "assistant")}
    cuts |= {h: set(data[h][WHOLE]) for h in done}
    res = {}
    for name, keys in cuts.items():
        if not keys:
            continue
        cell = res[name] = dict(questions=len(keys), versions={})
        pick = lambda c, i: {k: merged[c][k][i] for k in keys}
        for c in (WHOLE, *VERSIONS, FIX, PLAIN, *more):
            v = {m: round(sum(pick(c, i).values()) / len(keys), 4) for i, m in enumerate(MEASURES)} | dict(tokens=round(sum(pick(c, 3).values()) / len(keys)))
            if c != WHOLE and len(keys) > 1:
                v |= {f"{m}_minus_whole": paired(pick(c, i), pick(WHOLE, i)) for i, m in enumerate(MEASURES)}
            cell["versions"][c] = v
        cell["steps"] = {b: paired(pick(b, 0), pick(a, 0)) for a, b in zip(VERSIONS[:3], VERSIONS[1:3])}
        compare_more(cell, pick, more, len(keys))
    whole = set(merged[WHOLE])
    res["curve"] = {c: {str(b): round(sum(merged[c][k][4 + j] for k in whole) / len(whole), 4) for j, b in enumerate(CURVE)}
                    | {"2000": round(sum(merged[c][k][2] for k in whole) / len(whole), 4)} for c in merged}
    checks = [fix_check(out_dir(h), questions(h)) for h in done]
    res["fetch_check"] = dict(identical=sum(c[0] for c in checks), compared=sum(c[1] for c in checks))
    empty = [switched_off_empty(out_dir(h), questions(h)) for h in done]
    res["switched_off"] = dict(empty=sum(e[0] for e in empty), read=sum(e[1] for e in empty))
    (U.OUT / "PARTS_REAL.json").write_text(json.dumps(res, indent=1) + "\n")
    iv = lambda t: f"{100 * t['diff']:+.1f} [{100 * t['ci95'][0]:+.1f}, {100 * t['ci95'][1]:+.1f}]" if t and t["ci95"] else "—"
    md = ["# ICE's parts on the six people: evidence found", "", "Written by `experiments/final/parts_real.py --report`; do not edit by hand. Each question once, at its last point.", ""]
    fc, so, _ = res.pop("fetch_check"), res.pop("switched_off"), res.pop("curve")
    md += [f"Memory always fetched, where ICE fetched it anyway: {fc['identical']} of {fc['compared']} reads identical to ICE without its reranker.", ""]
    for name, cell in res.items():
        md += [f"## {name} ({cell['questions']} questions)", "", "| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |", "|" + "---|" * 8]
        md += [f"| {NAMES[c]} | {100 * v['found']:.1f} | {100 * v['top10']:.1f} | {100 * v['first2k']:.1f} | {v['tokens']:,} | "
               + " | ".join(iv(v.get(f"{m}_minus_whole")) for m in MEASURES) + " |"
               for c, v in cell["versions"].items()] + [""]
        md += more_md(cell, iv)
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
