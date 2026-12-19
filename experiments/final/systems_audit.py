"""Where each memory loses what an answer needs: written, returned, words kept, answered right (2026-12-19; paper 2's audit; no model call).

The same four steps for ICE, plain vector search, Mem0, A-Mem and Graphiti, on the same questions, from what was saved:

  written    the store holds a record made from every turn the key cites (for the value that holds now, why_wrong.needed), made
             before the question was asked. Mem0, A-Mem and Graphiti: their whole final store, read with their own format by
             baselines/dump_stores.py (every record names the exchanges it came from). ICE and vector search keep every exchange as
             it was said, so they write everything by design: not measured, shown as such.
  returned   every cited turn is among the turns the pieces given to the answerer came from (the saved selection). The three
             systems give their own search's first 10 (run_baseline.MEMORIES; A-Mem adds its links), ICE and vector search fill a
             budget of ~30,000 tokens, so "returned in the first ten pieces" is shown beside it
  kept       the key's quoted words stand in the text given to the answerer (each citation's quote, words compared after
             lowering case and dropping punctuation; the share of the question's quotes found)
  right      the saved grade (m1), where the system was graded: on the six people the three systems were not

Also "kept when written": the quoted words in the records the store made from those turns, whether returned or not. It separates a
detail lost when writing (Mem0 and Graphiti rewrite a turn as short statements, by design) from one lost when searching.

Each question once per system, the same set for all five: the questions where every system's selection is saved. A question is
placed at the FIRST step it fails. Exploratory (Added). Exact words are a strict test for a system that rewrites: a statement can keep
the meaning without the words, so "kept" is beside "right", and nothing here says a rewrite lost the meaning.

LoCoMo (other people's conversations, questions and evidence marks; all five systems answered and graded, Muse 1.2 answering and
Muse 1.3 judging, FINAL's LoCoMo run). The three systems' LoCoMo memories were saved as text, so a piece is traced back: Mem0's and
Graphiti's to the SESSION their store records for it (baselines/dump_stores.py --locomo), A-Mem's notes and ICE's and vector search's
pieces to the TURN (A-Mem's notes hold the messages as said). So two rows: every evidence session returned (all five) and every
evidence turn returned (three). Beside them: every word of the short answer key in the returned text, with a chance level for it
(the same count with the key of another question of the same conversation, fixed seed; the same for sessions: that question's
evidence sessions), and right. Questions about time are kept;
LoCoMo's adversarial questions (no evidence) are left out.

    uv run --no-sync python experiments/final/systems_audit.py      writes experiments/final/results/SYSTEMS_AUDIT.{json,md}
needs logs/z4-run-main/store-dumps/ (baselines/dump_stores.py).
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import breakdowns as B  # noqa: E402
from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.why_wrong import needed  # noqa: E402

SYSTEMS = ("ICE", "vector", "A-Mem", "Mem0", "Graphiti")
STORE = {"A-Mem": "amem", "Mem0": "mem0", "Graphiti": "graphiti"}
DUMPS = U.Z4 / "store-dumps"
SUITES = (("six people", U.REAL), ("the author's", U.PRIVATE), ("synthetic", U.SYNTHETIC))
STAGES = ("not written", "written, not returned", "returned, words not kept", "words kept", "returned, the key has no quotes")


def store(system, h):
    """{turn: [(record added at turn, removed at turn or None, normalised text)]} for one system's final store."""
    out = defaultdict(list)
    for r in json.loads((DUMPS / f"{STORE[system]}-{h}.json").read_text())["records"]:
        for t in r["turns"]:
            out[t].append((r["added"], r["removed"], B.words(r["text"])))
    return out


def checkpoint(ask):
    return int(ask.split("@", 1)[1].split("#", 1)[0])


def quotes(o, turns):
    """The key's quotes for the cited turns, normalised; empty quotes dropped."""
    qs = [B.words(c.get("quote") or "") for c in (o.get("reference") or {}).get("citations") or []
          if c.get("turn") is not None and int(c["turn"]) in turns]
    return [q for q in qs if q]


def rows(h, obs):
    """{system: [(ask, written, returned, kept, kept_when_written, right or None, returned in the first ten)]} on the asks every system has a selection for."""
    occ, places = E.keys(h), E.selections(h)
    stores = {s: store(s, h) for s in STORE}
    asks = sorted({a for folder, conds in U.sources(h) if "full_default" in conds for a in U.per_question(folder)})
    out = defaultdict(list)
    for a in asks:
        o = occ.get(a)
        if o is None or o.get("expected_abstention"):
            continue
        need = needed(o)
        if not need:
            continue
        sel = {s: B.selection(places[s], a) for s in SYSTEMS}
        if any(v is None for v in sel.values()):
            continue
        q, cp = quotes(o, need), checkpoint(a)
        for s in SYSTEMS:
            got = set().union(*[R.source_turns(p) for p in sel[s]]) if sel[s] else set()
            top = set().union(*[R.source_turns(p) for p in sel[s][:10]]) if sel[s] else set()
            text = B.words(" \n ".join(p.get("text") or "" for p in sel[s]))
            if s in STORE:
                live = {t: [w for added, removed, w in stores[s].get(t, ()) if added <= cp and (removed is None or removed > cp)] for t in need}
                written = all(live[t] for t in need)
                pool = " \n ".join(w for t in need for w in live[t])
                kept_written = sum(x in pool for x in q) / len(q) if q else None
            else:
                written, kept_written = True, (1.0 if q else None)
            kept = sum(x in text for x in q) / len(q) if q else None
            right = obs.get((s, f"{h}|{a}"))
            out[s].append((a, written, need <= got, kept, kept_written, None if right is None else int(right["m1"]), need <= top))
    return out


def stage(written, returned, kept):
    if not written:
        return "not written"
    if not returned:
        return "written, not returned"
    if kept is None:
        return "returned, the key has no quotes"
    return "words kept" if kept == 1 else "returned, words not kept"


def share(rows_, key, value=lambda r: r):
    """Share over questions, interval over families: rows_ is [(family, x)] with x in 0..1 or None (left out)."""
    fams = defaultdict(list)
    for f, x in rows_:
        if x is not None:
            fams[f].append(x)
    if not fams:
        return None
    avg = lambda g: sum(map(sum, g)) / sum(map(len, g))
    return dict(n=sum(map(len, fams.values())), share=round(avg(list(fams.values())), 4), ci95=U.boot(fams, avg))


def analyse(hs):
    obs, _, _ = U.observations(hs)
    every = defaultdict(list)
    for h in hs:
        for s, r in rows(h, obs).items():
            every[s] += [(h, *x) for x in r]
    res = {}
    for s in SYSTEMS:
        r = every[s]
        fam = lambda x: U.family(f"{x[0]}|{x[1]}")
        st = [(fam(x), stage(x[2], x[3], x[4])) for x in r]
        graded = [x for x in r if x[6] is not None]
        res[s] = dict(
            questions=len(r), graded=len(graded),
            written=share([(fam(x), float(x[2])) for x in r], "w") if s in STORE else "every exchange, by design",
            returned=share([(fam(x), float(x[3])) for x in r], "r"),
            returned_top10=share([(fam(x), float(x[7])) for x in r], "t"),
            kept=share([(fam(x), None if x[4] is None else float(x[4] == 1)) for x in r], "k"),
            kept_when_written=share([(fam(x), None if x[5] is None else float(x[5] == 1)) for x in r], "kw") if s in STORE else "by design",
            stages={k: round(sum(1 for _, v in st if v == k) / len(st), 4) for k in STAGES},
            right=share([(fam(x), float(x[6])) for x in graded], "a"),
            right_by_stage={k: share([(fam(x), float(x[6])) for x in graded if stage(x[2], x[3], x[4]) == k], k) for k in STAGES},
        )
    return res


LOCOMO = ("conv-26", "conv-30", "conv-41", "conv-42", "conv-43", "conv-44", "conv-47", "conv-48", "conv-49", "conv-50")
KS = (1, 3, 5, 10)
LOCOMO_COND = {"ICE": "full_default", "ICE 2K": "full_b2000", "vector": "bare_vector", "A-Mem": "amem", "Mem0": "mem0", "Graphiti": "graphiti"}
STOP = set("a an the of to in on at for and or is was were are be by with her his their she he they it its that this from as had has have not no yes".split())


def stem(w):
    for suf in ("ing", "ies", "es", "ed", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[:-len(suf)]
    return w


def key_words(text):
    import re
    return {stem(w) for w in re.findall(r"[a-z0-9]+", str(text).lower()) if w not in STOP}


def locomo_conv(conv):
    """[(ask, {system: (sessions returned all, turns returned all or None, answer words all there, chance, right)})] for one conversation."""
    import random
    import re
    from experiments.z2.histories import HISTORIES
    h, F = f"LOCOMO-{conv}", U.FINAL
    originals = json.loads(HISTORIES[h].path("originals").read_text())
    session, n, last, said = {}, 0, None, {}
    from datetime import datetime, timedelta
    for r in originals:
        when = datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00"))
        if last is None or when - last >= timedelta(hours=6):
            n += 1
        last, t = when, int(r["turn_number"])
        session[t] = f"s{n}"
        for m in (r["prompt"], r["response"]):
            if m:
                said[B.words(m)] = t
    stores = {s: {B.words(x["text"]): set(x["sessions"]) for x in json.loads((DUMPS / f"locomo-{s.lower()}-{conv}.json").read_text())["records"]}
              for s in ("Mem0", "Graphiti")}
    grades = {}
    for p in [*F.glob(f"grade-LOCOMO-{conv}/locomo-grades.jsonl"), *F.glob(f"grade-baseline-*-LOCOMO-{conv}/locomo-grades.jsonl")]:
        for line in p.read_text().splitlines():
            g = json.loads(line)
            if g.get("status", "graded") == "graded" and g.get("j") is not None:
                grades[(g["condition"], g["key"].split("|", 1)[1])] = int(g["j"])
    occ = {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o for o in json.loads((ROOT / f"logs/final-locomo/{conv}/occurrences.json").read_text())}

    def unit(folder, cond, a):
        import hashlib
        for name in (hashlib.sha256(a.encode()).hexdigest()[:24], a):
            p = folder / "units" / cond / f"{name}.json"
            if p.exists():
                return json.loads(p.read_text())["stage"]
        return None

    def pieces(system, a):
        """(turns or None, sessions, text) of what the system returned."""
        if system in ("ICE", "ICE 2K", "vector"):
            st = unit(F / f"local-read-LOCOMO-{conv}", LOCOMO_COND[system], a)
            if st is None:
                return None
            sel = st.get("selected") or []
            per = [R.source_turns(p) for p in sel]
            turns = set().union(*per) if sel else set()
            return turns, {session[t] for t in turns if t in session}, " \n ".join(p.get("text") or "" for p in sel), \
                [{session[t] for t in x if t in session} for x in per]
        st = unit(F / f"local-baseline-{LOCOMO_COND[system]}-LOCOMO-{conv}", LOCOMO_COND[system], a)
        if st is None:
            return None
        mem = [str(m) for m in st.get("memories") or []]
        text = " \n ".join(mem)
        if system == "A-Mem":
            notes = [x for m in mem for x in re.split(r"talk start time:", m) if x.strip()]
            turns, order = set(), []                   # A-Mem returns its notes as one text, in its search order: each note is a piece
            for x in notes:
                body = B.words(x.split("memory content:", 1)[-1].split("memory context:", 1)[0])
                here = {t for msg, t in said.items() if msg and msg in body}
                turns |= here
                order.append({session[t] for t in here})
            return turns, {session[t] for t in turns}, text, order
        sess, order = set(), []
        for m in mem:
            core = re.sub(r" \((from|valid from|no longer valid from) [0-9-]+\)", "", m)
            core = core.split(": ", 1)[1] if system == "Mem0" and ": " in core else core
            here = stores[system].get(B.words(core), set())
            sess |= here
            order.append(here)
        return None, sess, text, order

    asks = sorted(a for a, o in occ.items() if str(o.get("expected_abstention")) != "True" and R.cited(o))
    rng, out = random.Random(1), []
    for a in asks:
        o, ev = occ[a], R.cited(occ[a])
        key = key_words((o.get("reference") or {}).get("answer") if isinstance(o.get("reference"), dict) else o.get("reference"))
        b = occ[rng.choice([b for b in asks if occ[b]["family"] != o["family"]])]
        other, other_sess = key_words(b["reference"]["answer"]), {session[t] for t in R.cited(b)}
        row = {}
        for s in LOCOMO_COND:
            got, right = pieces(s, a), grades.get((LOCOMO_COND[s], a))
            if got is None or right is None or not key:
                break
            turns, sess, text, order = got
            words = key_words(text)
            need = {session[t] for t in ev}
            at = tuple(need <= set().union(set(), *order[:k]) for k in KS)
            row[s] = (need <= sess, None if turns is None else ev <= turns,
                      key <= words, (other <= words) if other else None, right, other_sess <= sess, at, o.get("type"))
        else:
            out.append((a, row))
    return out


def locomo():
    every = []
    for conv in LOCOMO:
        every += [(f"LOCOMO-{conv}|{a}", r) for a, r in locomo_conv(conv)]
    fam = lambda k: k.split("@", 1)[0]
    res = dict(questions=len(every))
    for s in LOCOMO_COND:
        col = lambda i: [(fam(k), None if r[s][i] is None else float(r[s][i])) for k, r in every]
        res[s] = dict(session=share(col(0), "s"), session_chance=share(col(5), "sc"), turn=share(col(1), "t"), words=share(col(2), "w"), chance=share(col(3), "c"),
                      right=share(col(4), "r"),
                      right_if_session=share([(fam(k), float(r[s][4])) for k, r in every if r[s][0]], "rs"),
                      right_if_not=share([(fam(k), float(r[s][4])) for k, r in every if not r[s][0]], "rn"),
                      at_k={k: share([(fam(x), float(r[s][6][i])) for x, r in every], f"k{k}") for i, k in enumerate(KS)},
                      by_type={t: share([(fam(x), float(r[s][0])) for x, r in every if r[s][7] == t], f"t{t}")
                               for t in sorted({r[s][7] for _, r in every} - {None})})
    return res


def pct(x):
    if not isinstance(x, dict):
        return x if isinstance(x, str) else "—"
    ci = f" [{100 * x['ci95'][0]:.1f}, {100 * x['ci95'][1]:.1f}]" if x.get("ci95") else ""
    return f"{100 * x['share']:.1f}{ci}"


def markdown(res):
    loc = res.get("LoCoMo")
    res = {k: v for k, v in res.items() if k != "LoCoMo"}
    lines = ["# Where each memory loses what an answer needs (Added, exploratory)", "",
             "Written by `experiments/final/systems_audit.py`; do not edit by hand. Same questions for all five systems within a suite; "
             "% of questions with every cited turn (written, returned) or every quote (kept), 95% interval over families. "
             "ICE and plain vector keep every exchange as said, so 'written' is by design. Exact words are strict for a memory "
             "that rewrites: read 'kept' beside 'right'.", ""]
    for suite, by in res.items():
        n = by["ICE"]["questions"]
        lines += [f"## {suite} ({n} questions)", "", "| system | written | returned | in the first ten pieces | words kept | words kept when written | right |",
                  "|---|---|---|---|---|---|---|"]
        for s in SYSTEMS:
            v = by[s]
            lines.append(f"| {s} | {pct(v['written'])} | {pct(v['returned'])} | {pct(v['returned_top10'])} | {pct(v['kept'])} | {pct(v['kept_when_written'])} | "
                         f"{pct(v['right']) if v['graded'] else 'not graded'} |")
        lines += ["", "Where a question stops (% of questions), and right answers there:", "",
                  "| system | " + " | ".join(STAGES) + " |", "|---" * (len(STAGES) + 1) + "|"]
        for s in SYSTEMS:
            v = by[s]
            cell = lambda k: f"{100 * v['stages'][k]:.1f}" + (f" (right {pct(v['right_by_stage'][k])})" if v["graded"] and v["right_by_stage"][k] else "")
            lines.append(f"| {s} | " + " | ".join(cell(k) if v["stages"][k] else "—" for k in STAGES) + " |")
        lines.append("")
    if loc:
        lines += [f"## LoCoMo ({loc['questions']} questions; others' conversations and evidence marks; Muse answering and judging)", "",
                  "| system | evidence session returned | by chance | evidence turn returned | answer words there | by chance | right | right if session returned | right if not |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for s in LOCOMO_COND:
            v = loc[s]
            lines.append(f"| {s} | {pct(v['session'])} | {pct(v['session_chance'])} | {pct(v['turn']) if v['turn'] else 'not traceable'} | {pct(v['words'])} | {pct(v['chance'])} | "
                         f"{pct(v['right'])} | {pct(v['right_if_session'])} | {pct(v['right_if_not'])} |")
        lines.append("")
        lines += ["### Where the evidence session sits: every evidence session within the first k pieces returned", "",
                  "| system | " + " | ".join(f"first {k}" for k in KS) + " |", "|---|" + "---|" * len(KS)]
        lines += [f"| {s} | " + " | ".join(pct(loc[s]['at_k'][k]) for k in KS) + " |" for s in LOCOMO_COND]
        lines += ["", "Pieces in each system's own order (ICE and vector: as selected; Mem0, Graphiti: their search's; A-Mem: its notes, the ten found and then their links)."]
        types = sorted(loc["ICE"]["by_type"])
        lines += ["", "### Every evidence session returned, by LoCoMo's question type (as the export names its categories)", "",
                  "| system | " + " | ".join(f"{t} ({loc['ICE']['by_type'][t]['n'] if 'n' in loc['ICE']['by_type'][t] else ''})" for t in types) + " |",
                  "|---|" + "---|" * len(types)]
        lines += [f"| {s} | " + " | ".join(pct(loc[s]['by_type'][t]) for t in types) + " |" for s in LOCOMO_COND]
        lines.append("")
    return "\n".join(lines)


def main():
    res = {name: analyse(hs) for name, hs in SUITES}
    res["LoCoMo"] = locomo()
    (U.OUT / "SYSTEMS_AUDIT.json").write_text(json.dumps(res, indent=1) + "\n")
    (U.OUT / "SYSTEMS_AUDIT.md").write_text(markdown(res))
    print(markdown(res))


if __name__ == "__main__":
    main()
