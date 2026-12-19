"""Does ICE need all its parts on someone else's test? ICE's simpler versions read the ten LoCoMo conversations again (2026-12-19).

The same versions and measures as parts_real.py (the six people), on LoCoMo's saved stores (FINAL's LoCoMo replays):

  warm_vector     ICE's search by meaning over its own stored exchanges, ordered by the reranking model (arm vector_only: the other legs off, reranker on; TRAPS 185)
  add_1_bm25      and search by keywords, fused, with the reranking model OFF (group 2 of the build-up order)
  add_2_rerank    and the reranking model: two searches and a reranker. No facts, no fetch rule, no fading, no time search, no standing notes
  live_loo_rerank the whole system as tested, without its reranking model (which also loses the rescue of held-back questions, TRAPS #183)
  live_loo_rerank_fetch  the same with memory always fetched, read only where live_loo_rerank came back empty and on a few others
                  (parts_real.py's rule; run_final.py stages parts-locomo-fix-<conv>, after parts-locomo-<conv>)
  full_default    the whole system as tested: FINAL's saved LoCoMo reads, not read again

Evidence found only, no model answers or judges: in the whole memory, in its ten best pieces, and in its first 2,000 tokens (the same
order, the best pieces that fit). Evidence is the turns LoCoMo's own evidence marks point to. Every question with evidence (LoCoMo's
categories 1 to 4; the adversarial ones have none), once, at the conversation's end, as FINAL asked them. Each version fills the budget
ICE sets itself; at that budget ICE holds nearly a whole LoCoMo conversation, so the ten-pieces and 2,000-token columns carry the result.
Beside them, saved and not read again: ICE's own 2K reads (full_b2000, chosen again at 2,000 tokens) and plain vector search
(bare_vector, FINAL's LoCoMo frame: undated). Measures of what was found are the same in every LoCoMo answer setup (none is answered here).

    run_final.py stages parts-locomo-<conv>; four versions x about 1,500 questions
    uv run --no-sync python experiments/final/parts_locomo.py --asks      writes the questions (also done by the stage)
    uv run --no-sync python experiments/final/parts_locomo.py --report    writes experiments/final/results/PARTS_LOCOMO.{json,md}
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
from experiments.final.parts_real import CURVE, FIX, MEANING_NAMES, VERSIONS, compare_more, fix_check, fixed_unit, measure, merge_more, more_md, read_more, switched_off_empty, unit, write_fix_asks  # noqa: E402

CONVERSATIONS = ("conv-26", "conv-30", "conv-41", "conv-42", "conv-43", "conv-44", "conv-47", "conv-48", "conv-49", "conv-50")
MEASURES = ("found", "top10", "first2k")
WHOLE, SMALL, PLAIN = "full_default", "full_b2000", "bare_vector"
NAMES = {WHOLE: "ICE, whole", "warm_vector": "meaning, reranked", "add_1_bm25": "meaning + keywords, not reranked", "add_2_rerank": "meaning + keywords + reranker",
         "live_loo_rerank": "ICE without its reranker (and so without its rescue)", FIX: "ICE without its reranker, memory always fetched", SMALL: "ICE, whole, its own 2K reads", PLAIN: "plain vector search (messages, undated)",
         **MEANING_NAMES}
SAVED = (WHOLE, SMALL, PLAIN)
MORE = ("meaning_fetch", "meaning_norerank_fetch")     # read after paper 2's first review (run_final.py parts-meaning-locomo-<conv>)


def history(conv):
    return f"LOCOMO-{conv}"


def out_dir(conv):
    return U.FINAL / f"parts-locomo-{conv}"


def asks_path(conv):
    return ROOT / "logs" / "final-locomo" / conv / "asks-parts.json"


def occurrences(conv):
    return {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o
            for o in json.loads((ROOT / "logs" / "final-locomo" / conv / "occurrences.json").read_text())}


def abstains(o):
    return str(o.get("expected_abstention")).strip().lower() == "true"


def questions(conv):
    """FINAL's LoCoMo asks that have evidence, as the reads take them."""
    occ = occurrences(conv)
    asks = json.loads((ROOT / "logs" / "final-locomo" / conv / "asks.json").read_text())
    return [a for a in asks if a["kind"] == "question" and a["id"] in occ and not abstains(occ[a["id"]]) and R.cited(occ[a["id"]])]


def fix_path(conv):
    return ROOT / "logs" / "final-locomo" / conv / "asks-parts-fix.json"


def write_fix(conv):
    return write_fix_asks(fix_path(conv), questions(conv), out_dir(conv))


def write_asks(conv):
    path = asks_path(conv)
    path.write_text(json.dumps(questions(conv), indent=1, ensure_ascii=False) + "\n")
    return path


def rows(conv):
    """{version: {"conv|ask": (found, in ten pieces, in 2,000 tokens, memory tokens)}} on the questions every version has read, and {"conv|ask": type}."""
    occ, saved, got, kinds = occurrences(conv), U.FINAL / f"local-read-{history(conv)}", defaultdict(dict), {}
    for a in questions(conv):
        ask, ev = a["id"], R.cited(occ[a["id"]])
        row = {}
        for c in (*SAVED, *VERSIONS, FIX):
            path = fixed_unit(out_dir(conv), ask) if c == FIX else unit(saved if c in SAVED else out_dir(conv), c, ask)
            if path is None:
                break
            row[c] = measure(json.loads(path.read_text())["stage"].get("selected") or [], ev)
        else:
            read_more(row, out_dir(conv), ask, ev, MORE)
            kinds[f"{conv}|{ask}"] = occ[ask].get("type")
            for c, v in row.items():
                got[c][f"{conv}|{ask}"] = v
    return got, kinds


def report():
    data, kinds = {}, {}
    for conv in CONVERSATIONS:
        data[conv], k = rows(conv)
        kinds.update(k)
    done = [c for c in CONVERSATIONS if data[c]]
    merged = {c: {k: v for conv in done for k, v in data[conv][c].items()} for c in (*SAVED, *VERSIONS, FIX)}
    more = merge_more(merged, [data[c] for c in done], MORE)
    cuts = {"ten conversations" if len(done) == len(CONVERSATIONS) else "so far: " + ", ".join(done): set(merged[WHOLE])}
    cuts |= {f"{t} questions": {k for k in merged[WHOLE] if kinds[k] == t} for t in sorted({*kinds.values()} - {None})}
    res = {}
    for name, keys in cuts.items():
        if not keys:
            continue
        cell = res[name] = dict(questions=len(keys), versions={})
        pick = lambda c, i: {k: merged[c][k][i] for k in keys}
        for c in (WHOLE, *VERSIONS, FIX, SMALL, PLAIN, *more):
            v = {m: round(sum(pick(c, i).values()) / len(keys), 4) for i, m in enumerate(MEASURES)} | dict(tokens=round(sum(pick(c, 3).values()) / len(keys)))
            if c != WHOLE and len(keys) > 1:
                v |= {f"{m}_minus_whole": paired(pick(c, i), pick(WHOLE, i)) for i, m in enumerate(MEASURES)}
            cell["versions"][c] = v
        cell["steps"] = {b: paired(pick(b, 0), pick(a, 0)) for a, b in zip(VERSIONS[:3], VERSIONS[1:3])}
        compare_more(cell, pick, more, len(keys))
        if len(keys) > 1:                  # ICE's real 2K read against vector search's 2K cut, which equals its real read (parts_real.REAL2K)
            cell["real2k_plain_minus_whole"] = paired(pick(PLAIN, 2), pick(SMALL, 0))
    whole = set(merged[WHOLE])
    res["curve"] = {c: {str(b): round(sum(merged[c][k][4 + j] for k in whole) / len(whole), 4) for j, b in enumerate(CURVE)}
                    | {"2000": round(sum(merged[c][k][2] for k in whole) / len(whole), 4)} for c in merged}
    checks = [fix_check(out_dir(c), questions(c)) for c in done]
    res["fetch_check"] = dict(identical=sum(c[0] for c in checks), compared=sum(c[1] for c in checks))
    empty = [switched_off_empty(out_dir(c), questions(c)) for c in done]
    res["switched_off"] = dict(empty=sum(e[0] for e in empty), read=sum(e[1] for e in empty))
    (U.OUT / "PARTS_LOCOMO.json").write_text(json.dumps(res, indent=1) + "\n")
    iv = lambda t: f"{100 * t['diff']:+.1f} [{100 * t['ci95'][0]:+.1f}, {100 * t['ci95'][1]:+.1f}]" if t and t["ci95"] else "—"
    md = ["# ICE's parts on LoCoMo: evidence found", "",
          "Written by `experiments/final/parts_locomo.py --report`; do not edit by hand. Evidence found only: nothing answered. Every LoCoMo question with evidence, once.", ""]
    fc, so, _ = res.pop("fetch_check"), res.pop("switched_off"), res.pop("curve")
    md += [f"Memory always fetched, where ICE fetched it anyway: {fc['identical']} of {fc['compared']} reads identical to ICE without its reranker.", ""]
    for name, cell in res.items():
        md += [f"## {name} ({cell['questions']} questions)", "", "| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |", "|" + "---|" * 8]
        md += [f"| {NAMES[c]} | {100 * v['found']:.1f} | {100 * v['top10']:.1f} | {100 * v['first2k']:.1f} | {v['tokens']:,} | "
               + " | ".join(iv(v.get(f"{m}_minus_whole")) for m in MEASURES) + " |"
               for c, v in cell["versions"].items()] + [""]
        md += more_md(cell, iv)
    (U.OUT / "PARTS_LOCOMO.md").write_text("\n".join(md))
    print("\n".join(md))


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--asks", action="store_true")
    p.add_argument("--report", action="store_true")
    args = p.parse_args()
    if args.asks:
        for conv in CONVERSATIONS:
            write_asks(conv)
            print(conv, len(questions(conv)))
    if args.report:
        report()


if __name__ == "__main__":
    main()
