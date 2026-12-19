"""Does ICE need all its parts on LongMemEval? ICE's simpler versions read FINAL's kept LongMemEval stores again (2026-12-19).

The versions of parts_real.py (the six people) and parts_locomo.py, on LongMemEval-S's 100-question slice, every question with evidence
(LongMemEval's has_answer turns; the abstention questions have none), each from the store FINAL kept for it (restored, not replayed;
official_judges.py's re-read path: one child per scratch database):

  warm_vector, add_1_bm25, add_2_rerank, live_loo_rerank   as in parts_real.py
  live_loo_rerank_fetch                                    read on every question here (100 questions: no shortcut needed)
  full                                                     ICE as FINAL read it (LongMemEval's ICE condition), saved, not read again
  full_b2000                                               ICE's own 2K reads (official_judges.py lme-reread --mode b2000), saved
  bare_vector                                              plain vector search, FINAL's saved reads

Evidence found only, no model answers or judges: in the whole memory, in its ten best pieces, and in its first 2,000 tokens (the same
order, the best pieces that fit). A piece of ICE's counts through the turn its text comes from (retrieval_at_k.py lme(): its codex facts
carry no turn here and count as finding nothing, the conservative direction for ICE). A LongMemEval history is several times ICE's
budget, so the versions differ in the whole memory too, unlike LoCoMo.
One departure from the six people: the versions read with ICE's fading as the store was kept (FINAL read LongMemEval live), not the
neutral overlay, which needs a replay's event log the kept stores do not have.

    run_final.py stages parts-lme (GPU, about 1.5 h)
    uv run --no-sync python experiments/final/parts_lme.py read        the parent: one child per database, resumable
    uv run --no-sync python experiments/final/parts_lme.py --report    writes experiments/final/results/PARTS_LME.{json,md}
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import uuid
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import official_judges as J  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.parts import paired  # noqa: E402
from experiments.final.parts_real import FIX, MEANING_NAMES, VERSIONS, compare_more, first_tokens, more_md  # noqa: E402

POLICY = "ice-final-parts-lme-1"
OUT = J.RUN / "parts-lme"
READ = (*VERSIONS, FIX)
MORE = ("meaning_fetch", "meaning_norerank_fetch")     # read after paper 2's first review (`read --more`; run_final.py parts-meaning-lme)
MEASURES = ("found", "top10", "first2k")
WHOLE, SMALL, PLAIN = "full", "full_b2000", "bare_vector"
SAVED = {WHOLE: J.LME_FINAL, SMALL: J.REREAD["b2000"], PLAIN: J.LME_FINAL}
NAMES = {WHOLE: "ICE, whole", "warm_vector": "meaning, reranked", "add_1_bm25": "meaning + keywords, not reranked", "add_2_rerank": "meaning + keywords + reranker",
         "live_loo_rerank": "ICE without its reranker (and so without its rescue)", FIX: "ICE without its reranker, memory always fetched",
         SMALL: "ICE, whole, its own 2K reads", PLAIN: "plain vector search", **MEANING_NAMES}


def instances():
    from experiments.z2 import oracle as O
    O.select_dataset("s")
    return {i["question_id"]: i for i in O.load_instances()}


def evidence_of(inst):
    """(evidence turn numbers in replay order, {normalised text: turn}) — retrieval_at_k.py lme()'s mapping."""
    from experiments.z2 import oracle as O
    plan = O.layout(inst)
    order = [(slug, r) for slug in sorted(plan["conversations"]) for r in plan["conversations"][slug]]
    keys = {(e["slug"], e["turn"]) for e in plan["evidence"]}
    ev = {i + 1 for i, (slug, r) in enumerate(order) if (slug, r["turn_number"]) in keys}
    by_text = {}
    for i, (_, r) in enumerate(order, 1):
        for side in (r["prompt"], r["response"]):
            if norm(side):
                by_text.setdefault(norm(side), i)
    return ev, by_text, order


def plain_tokens(sel, order):
    """Plain vector's saved LongMemEval pieces name only (turn, role): their counts as its read made them (oracle.read: the chunk as
    rendered, numbered across sessions in session order, which is the name order on all 95 questions, checked 2026-12-19)."""
    from experiments.v3_repair.bare_vector import Chunk
    from src.memory import tokens
    out = []
    for p in sel:
        r = order[p["turn"] - 1][1]
        text = r["prompt"] if p["role"] == "user" else r["response"]
        out.append(dict(p, tokens=tokens.count(Chunk(p["turn"], p["role"], 0, len(text), text).render())))
    return out


def norm(t):
    return re.sub(r"\s+", " ", t or "").strip().lower()[:60]


def questions():
    """The slice's question ids that have evidence, in FINAL's order."""
    insts = instances()
    ids = [u["ask"]["id"] for u in J.final_units().values()]
    return [q for q in ids if evidence_of(insts[q])[0]]


def unit(cond, q):
    from experiments.z2.read_passes import unit_path
    p = unit_path(SAVED.get(cond, OUT), cond, q)
    return p if p.exists() else None


def read(qids=None, conds=READ):
    """Parent: each question in a child bound to the database its store was saved from; resumable (a question with every unit is skipped)."""
    from sqlalchemy.engine import make_url
    from src.api.config import settings
    todo = defaultdict(list)
    for q in qids or questions():
        if not all(unit(c, q) for c in conds):
            todo[J.snapshot_database(q)].append(q)
    for database, qs in sorted(todo.items()):
        url = make_url(settings.database_url).set(database=database).render_as_string(hide_password=False)
        code = subprocess.run([sys.executable, __file__, "child", "--database", database, *(["--more"] if conds == MORE else []), "--questions", *qs],
                              cwd=ROOT, env=dict(os.environ, DATABASE_URL=url, ICE_TEST_DATABASE=database)).returncode
        if code:
            raise SystemExit(f"a parts child failed on {database}: {code}")


def child(database, qids, conds=READ):
    if os.environ.get("ICE_TEST_DATABASE") != database or database == "ice_db":
        raise SystemExit("parts read refused: not bound to its own scratch database")
    from experiments.z2 import oracle as O
    from experiments.z2 import read_passes as R
    from src.api.db import SessionLocal
    from src.memory.models import Conversation
    insts, reader, conds = instances(), R.Reader(), R.select_conditions(",".join(conds))
    for q in qids:
        started, inst = time.time(), insts[q]
        plan = O.layout(inst)
        O.restore_final(J.LME_FINAL / "instances" / q)
        restored = time.time() - started
        ask, now = O.ask_of(inst), plan["question_time"]
        with SessionLocal() as db:
            conv = Conversation(id=uuid.uuid4(), memory_scope_type="auto", created_at=now)
            db.add(conv)
            db.commit()
            cid = str(conv.id)
        for name, spec in conds.items():
            path = R.unit_path(OUT, name, ask["id"])
            if path.exists():
                continue
            with SessionLocal() as db:
                stage = reader.read(db, cid, ask, spec["arm"], now, fixed_budget=spec.get("budget"), overrides=spec.get("settings"),
                                    flags=spec.get("flags"), harness=set(spec.get("harness", ())) - {"unmerged"})
            R.write_unit(path, dict(policy=POLICY, history="lme-oracle", condition=name, ask=ask, checkpoint=None, question_time=now,
                                    decay_overlay="live", stage=stage, reread=dict(database=database, restore_seconds=round(restored, 1))))
        print(json.dumps(dict(question=q, restore_s=round(restored, 1), total_s=round(time.time() - started, 1))), flush=True)
    return 0


def turns(cond, sel, by_text):
    out = []
    for p in sel:
        if cond == PLAIN:
            out.append({p["turn"]} if p.get("turn") else set())
            continue
        body = re.sub(r"^(\s*\[[^\]]*\]\s*)+", "", p.get("text") or "")
        m = re.match(r"(?:User|Assistant): (.*)", body, re.S)
        t = by_text.get(norm(m.group(1).split("\n\nAssistant:")[0])) if m else None
        out.append({t} if t else set())
    return out


def report():
    insts, got = instances(), defaultdict(dict)
    for q in questions():
        ev, by_text, order = evidence_of(insts[q])
        row = {}
        for c in (WHOLE, *READ, SMALL, PLAIN):
            path = unit(c, q)
            if path is None:
                break
            st = json.loads(path.read_text())["stage"]
            sel = plain_tokens(st.get("selected") or [], order) if c == PLAIN else st.get("selected") or []
            if c == PLAIN and abs(sum(p["tokens"] for p in sel) - (st.get("selected_tokens") or 0)) > 0:
                raise ValueError(f"{q}: plain vector's piece counts do not add up to its read's ({st.get('selected_tokens')})")
            s, small = E.score(turns(c, sel, by_text), ev), E.score(turns(c, first_tokens(sel), by_text), ev)
            row[c] = (s["found"], s["top10"], small["found"], sum(p.get("tokens") or 0 for p in sel))
        else:
            for c in MORE:                                   # read later: kept where read, never a reason to drop a question
                if (path := unit(c, q)) is not None:
                    sel = json.loads(path.read_text())["stage"].get("selected") or []
                    s, small = E.score(turns(c, sel, by_text), ev), E.score(turns(c, first_tokens(sel), by_text), ev)
                    row[c] = (s["found"], s["top10"], small["found"], sum(p.get("tokens") or 0 for p in sel))
            for c, v in row.items():
                got[c][f"LME|{q}"] = v                 # each question its own family (parts.paired's key form)
    keys = set(got[WHOLE])
    more = [c for c in MORE if keys and keys <= set(got.get(c, {}))]
    res = dict(questions=len(keys), versions={})
    if keys:
        pick = lambda c, i: {k: got[c][k][i] for k in keys}
        for c in (WHOLE, *READ, SMALL, PLAIN, *more):
            v = {m: round(sum(pick(c, i).values()) / len(keys), 4) for i, m in enumerate(MEASURES)} | dict(tokens=round(sum(pick(c, 3).values()) / len(keys)))
            if c != WHOLE and len(keys) > 1:
                v |= {f"{m}_minus_whole": paired(pick(c, i), pick(WHOLE, i)) for i, m in enumerate(MEASURES)}
            res["versions"][c] = v
        compare_more(res, pick, more, len(keys))
        if len(keys) > 1:                  # ICE's real 2K read against vector search's 2K cut, which equals its real read (parts_real.REAL2K)
            res["real2k_plain_minus_whole"] = paired(pick(PLAIN, 2), pick(SMALL, 0))
    (U.OUT / "PARTS_LME.json").write_text(json.dumps(res, indent=1) + "\n")
    iv = lambda t: f"{100 * t['diff']:+.1f} [{100 * t['ci95'][0]:+.1f}, {100 * t['ci95'][1]:+.1f}]" if t and t["ci95"] else "—"
    md = ["# ICE's parts on LongMemEval-S: evidence found", "",
          "Written by `experiments/final/parts_lme.py --report`; do not edit by hand. Evidence found only: nothing answered. FINAL's 100-question slice, the questions with evidence.", "",
          f"## {res['questions']} questions", "",
          "| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |", "|" + "---|" * 8]
    md += [f"| {NAMES[c]} | {100 * v['found']:.1f} | {100 * v['top10']:.1f} | {100 * v['first2k']:.1f} | {v['tokens']:,} | "
           + " | ".join(iv(v.get(f"{m}_minus_whole")) for m in MEASURES) + " |" for c, v in res["versions"].items()] + [""]
    md += more_md(res, iv)
    (U.OUT / "PARTS_LME.md").write_text("\n".join(md))
    print("\n".join(md))


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("what", nargs="?", choices=("read", "child"))
    p.add_argument("--database")
    p.add_argument("--questions", nargs="*")
    p.add_argument("--report", action="store_true")
    p.add_argument("--more", action="store_true", help="read the versions added after paper 2's first review (MORE)")
    args = p.parse_args()
    conds = MORE if args.more else READ
    if args.what == "read":
        read(args.questions, conds)
    elif args.what == "child":
        return child(args.database, args.questions, conds)
    if args.report:
        report()


if __name__ == "__main__":
    raise SystemExit(main())
