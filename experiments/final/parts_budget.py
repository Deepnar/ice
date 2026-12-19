"""Evidence found at a real memory budget, for whole ICE and its simpler versions, re-packed from the saved reads (reviews 2 and 3 of paper 2,
2026-12-19; no model, no GPU; TRAPS 186).

"In the first N tokens" used to be a cut of each version's full selection. A real read at a small budget packs differently: ICE's budget step
swaps a long exchange that does not fit for its summary instead of dropping it, so the cut undersold whole ICE (six people at 2K: cut 43.3,
real 56.7). ice_2k.py rebuilds a real 2K read from a saved full read by ICE's own budget code, proven against FINAL's real 2K reads
(1,379 / 1,390 identical, 2026-12-08). Here the same rebuild runs at every budget of CURVE for every version read on the six people and on
LoCoMo, each read first passing ice_2k's own check (re-packed at its own budget it must give the saved packing, shown pieces and prompt byte
for byte; a read that fails is counted and left out). Plain vector search is not re-packed: its pieces are single messages and its cut equals
its real 2K read (29.8 and 29.8 on the six people).

    uv run --no-sync python experiments/final/parts_budget.py      writes experiments/final/results/PARTS_BUDGET.{json,md}
"""
import collections
import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import ice_2k as I  # noqa: E402
from experiments.final import parts_locomo as L  # noqa: E402
from experiments.final import parts_real as P  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.parts import paired  # noqa: E402

BUDGETS = (500, 1000, 2000, 4000, 8000, 16000)
WHOLE = "full_default"
SMALL = "add_2_rerank"
VERSIONS = (WHOLE, "warm_vector", "add_1_bm25", SMALL, *P.MORE)


def store(history):
    from sqlalchemy import create_engine
    from sqlalchemy.engine import make_url
    from src.api.config import settings
    name = "ice_final_main_" + history.lower().replace("-", "_")
    return create_engine(make_url(settings.database_url).set(database=name)).connect()


def packed_found(unit, db, ev):
    """{budget: found} for one saved read, or (None, reason) when ice_2k's own-budget check fails."""
    stage = unit["stage"]
    if stage["evicted"]:
        return None, "the full read evicted a prompt block"
    if not stage["budgeted"]:
        return {b: 0.0 for b in BUDGETS}, None                     # nothing fetched: nothing at any budget
    frags = I.fragments(stage, db)
    from scripts.z1.seed_v3 import fragment
    packed, shown, messages = I.rebuild(stage, frags, stage["retrieval_budget"])
    if [fragment(p, include_text=True) for p in packed] != stage["budgeted"]:
        return None, "own-budget packing differs from the saved packing"
    if I.without_turns(I.shown_as_saved(shown, db, unit["checkpoint"], I.cold_rows_of(stage))) != I.without_turns(stage["selected"]):
        return None, "own-budget shown pieces differ from the saved ones"
    if messages != stage["prompt_messages"]:
        return None, "own-budget prompt differs from the saved prompt"
    out = {}
    for b in BUDGETS:
        _, shown, _ = I.rebuild(stage, frags, b)
        sel = I.shown_as_saved(shown, db, unit["checkpoint"], I.cold_rows_of(stage))
        I.carry_turns(sel, stage["selected"])
        out[b] = E.score([R.source_turns(p) for p in sel], ev)["found"]
    return out, None


def suite(items):
    """items: [(history, folder for whole ICE, folder for the versions, questions, keys)] -> {version: {"h|ask": {budget: found}}}, tally."""
    got, tally = collections.defaultdict(dict), collections.Counter()
    for h, whole_dir, parts_dir, qs, occ in items:
        db = store(h)
        for a in qs:
            ev = R.cited(occ[a["id"]])
            for c in VERSIONS:
                p = P.unit(whole_dir if c == WHOLE else parts_dir, c, a["id"])
                if p is None:
                    continue
                res, why = packed_found(json.loads(p.read_text()), db, ev)
                if res is None:
                    tally[f"{c}: {why}"] += 1
                    continue
                tally[f"{c}: re-packed"] += 1
                got[c][f"{h}|{a['id']}"] = res
        db.close()
    return got, tally


def summarise(got):
    keys = set(got[WHOLE])
    for c in got:
        keys &= set(got[c]) if c in (WHOLE, "warm_vector", "add_1_bm25", SMALL) else keys
    out = dict(questions=len(keys), versions={}, minus_whole={}, small_minus_whole={})
    for c, rows in got.items():
        if not keys <= set(rows):
            continue                                                  # read for only some questions so far
        out["versions"][c] = {str(b): round(sum(rows[k][b] for k in keys) / len(keys), 4) for b in BUDGETS}
        if c != WHOLE:
            out["minus_whole"][c] = {str(b): paired({k: rows[k][b] for k in keys}, {k: got[WHOLE][k][b] for k in keys}) for b in BUDGETS}
    return out


def main():
    logging.disable(logging.INFO)
    import structlog
    structlog.configure(wrapper_class=structlog.make_filtering_bound_logger(logging.WARNING))
    six = [(h, U.FINAL / f"local-read-real-{h}", P.out_dir(h), P.questions(h), E.keys(h)) for h in P.PEOPLE]
    loco = [(L.history(c), U.FINAL / f"local-read-{L.history(c)}", L.out_dir(c), L.questions(c), L.occurrences(c)) for c in L.CONVERSATIONS]
    res = {}
    for name, items in (("six people", six), ("LoCoMo", loco)):
        got, tally = suite(items)
        res[name] = summarise(got) | dict(reads=dict(tally))
        print(name, dict(tally), flush=True)
    (U.OUT / "PARTS_BUDGET.json").write_text(json.dumps(res, indent=1) + "\n")
    iv = lambda t: f"{100 * t['diff']:+.1f} [{100 * t['ci95'][0]:+.1f}, {100 * t['ci95'][1]:+.1f}]" if t and t.get("ci95") else "—"
    md = ["# Evidence found at a real memory budget, re-packed by ICE's own code (Z4, exploratory, no model)", "",
          "Written by `experiments/final/parts_budget.py`; do not edit by hand. TRAPS 186. Each read passes ice_2k's own-budget check first.", ""]
    for name, cell in res.items():
        md += [f"## {name} ({cell['questions']} questions)", "", "| version | " + " | ".join(f"{b:,}" for b in BUDGETS) + " |", "|---|" + "---|" * len(BUDGETS)]
        md += [f"| {P.NAMES.get(c, c)} | " + " | ".join(f"{100 * v[str(b)]:.1f}" for b in BUDGETS) + " |" for c, v in cell["versions"].items()]
        md += ["", "Minus whole ICE:", "", "| version | " + " | ".join(f"{b:,}" for b in BUDGETS) + " |", "|---|" + "---|" * len(BUDGETS)]
        md += [f"| {P.NAMES.get(c, c)} | " + " | ".join(iv(t[str(b)]) for b in BUDGETS) + " |" for c, t in cell["minus_whole"].items()]
        md += ["", "Reads: " + ", ".join(f"{k} {v}" for k, v in cell["reads"].items()), ""]
    (U.OUT / "PARTS_BUDGET.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
