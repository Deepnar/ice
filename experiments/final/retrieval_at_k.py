"""Retrieval at k on LSREP: recall@k, hit@k, precision@k and NDCG@k of each system's retrieved pieces against
the turns each question's answer key cites — from the saved contexts, no model call (2026-12-01).

A question's evidence is the set of turns its reference cites (synthetic: the plan's turns; private: the
ledger's quotes). A system's ranking is its selected pieces in the order it ranked them (ICE: reranker
score; plain vector: similarity; Mem0 / A-Mem / Graphiti: their own search order — they return ~10); a
piece is relevant when one of its source turns is cited. ICE's codex facts and summaries count through
their source turns, like any piece. Long context and recent only are not rankings (the window, in order)
and are left out. Never-said questions cite nothing and are left out.

  recall@k     share of the cited turns found among the top k pieces' source turns
  hit@k        share of questions with at least one cited turn in the top k
  precision@k  share of the top k pieces that are relevant (out of k, or of all pieces when fewer)
  NDCG@k       binary-relevance discounted gain of the top k, over the ideal ordering

Public benchmarks, same measures (added 2026-12-01):
  LoCoMo     the 10 conversations; evidence = the turns LoCoMo's own evidence ids map to (our export's
             citations); ICE, ICE at a 2K budget, plain vector. Mem0 / A-Mem / Graphiti ran LoCoMo through
             the earlier harness, which kept their memories as text without source turns — not computable.
  LongMemEval-S  the 100 questions; evidence = the turns LongMemEval marks has_answer, placed in replay
             order (oracle.layout); plain vector's pieces carry that order; ICE's stored turns are matched to
             it by their text, and its codex facts (no turn link in this run) count as not relevant — the
             conservative direction for ICE. Abstention questions (no evidence) left out.

    uv run --no-sync python experiments/final/retrieval_at_k.py
writes logs/final-run-main/retrieval-at-k.{json,md} (read by all_results.py, Part B2b).
"""
import collections
import hashlib
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

FINAL, Z4 = ROOT / "logs/final-run-main", ROOT / "logs/z4-run-main"
SUITES = {"synthetic (S1–S7, S9)": ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"),
          "private (A, SW, LAP, ICE2, B)": ("A", "SW", "LAP", "ICE2", "B")}
RANKED = ("full_default", "bare_vector")
SYSTEMS = ("mem0", "amem", "graphiti")
KS = (5, 10, 20, 50)


def occurrences(h):
    if h in SUITES["synthetic (S1–S7, S9)"]:
        path = ROOT / f"experiments/synth/plans/{h}.final-occurrences.json"
    elif h == "B":
        path = ROOT / "logs/z2-questions-final/B/occurrences.json"
    else:
        path = ROOT / f"logs/final-questions/{h}/occurrences.json"
    return {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o for o in json.loads(path.read_text())}


def cited(o):
    return {int(c["turn"]) for c in (o.get("reference") or {}).get("citations") or [] if c.get("turn") is not None}


ORDER = re.compile(r"\[Verified conversation order: (\d+)")


def source_turns(piece):
    """The turns a piece comes from. ICE's cold-storage pieces were saved with an empty source_turns and name their
    turn in the label the answering model read; without it they counted as finding nothing (found 2026-12-16)."""
    return set(piece.get("source_turns") or ()) or {int(n) for n in ORDER.findall(piece.get("text") or "")}


def ranking(units, cond, ask):
    for path in (units / "units" / cond / (hashlib.sha256(ask.encode()).hexdigest()[:24] + ".json"),
                 units / "units" / cond / f"{ask}.json"):
        if path.exists():
            sel = (json.loads(path.read_text()).get("stage") or {}).get("selected") or []
            return [source_turns(p) for p in sel]
    return None


def metrics(pieces, evidence):
    out = {}
    for k in KS:
        top = pieces[:k]
        found = set().union(*top) & evidence if top else set()
        rel = [bool(p & evidence) for p in top]
        dcg = sum(1 / math.log2(i + 2) for i, r in enumerate(rel) if r)
        ideal = sum(1 / math.log2(i + 2) for i in range(min(k, sum(bool(p & evidence) for p in pieces))))
        out[k] = dict(recall=len(found) / len(evidence), hit=float(bool(found)),
                      precision=sum(rel) / len(top) if top else 0.0, ndcg=dcg / ideal if ideal else 0.0)
    return out


def suite(histories):
    acc = collections.defaultdict(lambda: collections.defaultdict(list))
    sizes = collections.defaultdict(list)
    for h in histories:
        occ = occurrences(h)
        asks = set(json.loads((FINAL / f"grade-{h}" / "report.json").read_text())["scoring"]["per_question"])
        sources = [(FINAL / f"local-read-{h}", c) for c in RANKED] + [(Z4 / f"local-z4-wrap-{s}-{h}", s) for s in SYSTEMS]
        for ask in sorted(asks):
            ev = cited(occ.get(ask) or {})
            if not ev or (occ.get(ask) or {}).get("expected_abstention"):
                continue
            for units, cond in sources:
                pieces = ranking(units, cond, ask)
                if pieces is None:
                    continue
                sizes[cond].append(len(pieces))
                for k, m in metrics(pieces, ev).items():
                    acc[cond][k].append(m)
    return {cond: dict(questions=len(by[KS[0]]), pieces_median=sorted(sizes[cond])[len(sizes[cond]) // 2],
                       at={k: {m: round(sum(x[m] for x in rows) / len(rows), 4) for m in ("recall", "hit", "precision", "ndcg")}
                           for k, rows in by.items()})
            for cond, by in acc.items()}


LOCOMO_CONDITIONS = ("full_default", "full_b2000", "bare_vector")


def locomo():
    """LoCoMo: each conversation's citations against ICE / ICE-2K / plain vector rankings."""
    import glob
    acc = collections.defaultdict(lambda: collections.defaultdict(list))
    sizes = collections.defaultdict(list)
    for d in sorted(glob.glob(str(ROOT / "logs/final-locomo/conv-*"))):
        conv = Path(d).name
        occ = {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o
               for o in json.loads((Path(d) / "occurrences.json").read_text())}
        units = FINAL / f"local-read-LOCOMO-{conv}"
        for ask, o in occ.items():
            ev = cited(o)
            if not ev or o.get("expected_abstention"):
                continue
            for cond in LOCOMO_CONDITIONS:
                pieces = ranking(units, cond, ask)
                if pieces is None:
                    continue
                sizes[cond].append(len(pieces))
                for k, m in metrics(pieces, ev).items():
                    acc[cond][k].append(m)
    return summarise_acc(acc, sizes)


def lme():
    """LongMemEval-S: has_answer turns in replay order against ICE (`full`) and plain vector rankings."""
    import glob
    from experiments.z2 import oracle as O
    O.select_dataset("s")
    insts = {i["question_id"]: i for i in O.load_instances()}
    norm = lambda t: re.sub(r"\s+", " ", t or "").strip().lower()[:60]
    acc = collections.defaultdict(lambda: collections.defaultdict(list))
    sizes = collections.defaultdict(list)
    for f in sorted(glob.glob(str(FINAL / "local-lmes/units/full/*.json"))):
        qid = json.loads(Path(f).read_text())["ask"]["id"]
        plan = O.layout(insts[qid])
        order = [(slug, r) for slug in sorted(plan["conversations"]) for r in plan["conversations"][slug]]
        ev_keys = {(e["slug"], e["turn"]) for e in plan["evidence"]}
        ev = {i + 1 for i, (slug, r) in enumerate(order) if (slug, r["turn_number"]) in ev_keys}
        if not ev:
            continue
        by_text = {}
        for i, (_, r) in enumerate(order, 1):
            for side in (r["prompt"], r["response"]):
                if norm(side):
                    by_text.setdefault(norm(side), i)
        for cond in ("full", "bare_vector"):
            path = FINAL / "local-lmes/units" / cond / Path(f).name
            if not path.exists():
                continue
            sel = (json.loads(path.read_text()).get("stage") or {}).get("selected") or []
            pieces = []
            for p in sel:
                if cond == "bare_vector":
                    pieces.append({p["turn"]} if p.get("turn") else set())
                    continue
                body = re.sub(r"^(\s*\[[^\]]*\]\s*)+", "", p.get("text") or "")
                m = re.match(r"(?:User|Assistant): (.*)", body, re.S)
                t = by_text.get(norm(m.group(1).split("\n\nAssistant:")[0])) if m else None
                pieces.append({t} if t else set())
            name = "full_default" if cond == "full" else cond     # LongMemEval's ICE condition is `full`
            sizes[name].append(len(pieces))
            for k, m in metrics(pieces, ev).items():
                acc[name][k].append(m)
    return summarise_acc(acc, sizes)


def summarise_acc(acc, sizes):
    return {cond: dict(questions=len(by[KS[0]]), pieces_median=sorted(sizes[cond])[len(sizes[cond]) // 2],
                       at={k: {m: round(sum(x[m] for x in rows) / len(rows), 4) for m in ("recall", "hit", "precision", "ndcg")}
                           for k, rows in by.items()})
            for cond, by in acc.items()}


NAMES = {"full_default": "ICE", "full": "ICE", "full_b2000": "ICE, 2K budget", "bare_vector": "plain vector", "mem0": "Mem0", "amem": "A-Mem", "graphiti": "Graphiti"}


def markdown(res):
    lines = ["# Retrieval at k on LSREP (saved contexts; cited turns as relevance)", ""]
    for name, conds in res.items():
        lines += [f"## {name}", "", "| system | questions | pieces (median) | " +
                  " | ".join(f"R@{k} · P@{k} · NDCG@{k}" for k in KS) + " |", "|" + "---|" * (len(KS) + 3)]
        for c, x in conds.items():
            cells = [f"{100 * x['at'][k]['recall']:.1f} · {100 * x['at'][k]['precision']:.1f} · {100 * x['at'][k]['ndcg']:.1f}"
                     for k in KS]
            lines.append(f"| {NAMES.get(c, c)} | {x['questions']} | {x['pieces_median']} | " + " | ".join(cells) + " |")
        lines.append("")
    return "\n".join(lines) + "\n"


def main():
    res = {name: suite(hs) for name, hs in SUITES.items()}
    res["LoCoMo (10 conversations)"] = locomo()
    res["LongMemEval-S (100 questions)"] = lme()
    (FINAL / "retrieval-at-k.json").write_text(json.dumps(res, indent=1) + "\n")
    (FINAL / "retrieval-at-k.md").write_text(markdown(res))
    print(markdown(res))


if __name__ == "__main__":
    main()
