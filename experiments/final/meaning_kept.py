"""Meaning kept: the audit's "words kept" with a paraphrase credited (paper 2 review 1, 2026-12-19; local NLI, no answering model).

systems_audit.py counts a question's quoted words as kept only when they stand word for word in the text given to the answerer. Mem0 and
Graphiti rewrite a turn as short statements by design, so a statement can keep the meaning without the words. Here, on the same
questions and systems, each of the key's quotes for the needed turns (why_wrong.needed) counts as kept when it is

  in words    word for word in the text given to the answerer (systems_audit's own measure), or
  in meaning  entailed by a piece given to the answerer that came from a needed turn: ICE's source-support verifier
              (DeBERTa-v3-large NLI, src/memory/support.score_pairs, its threshold settings.source_support_threshold), premise =
              the piece in windows that fit the model with the quote, hypothesis = the quote; the best window counts.

A question keeps the meaning when every quote does. Pieces from other turns are not searched: a statement placed under the wrong
exchange is not credited (conservative). Two planted controls, scored the same way:
  positive    quotes that ARE kept word for word, against the piece that holds them: should be entailed almost always
  negative    another question's quote (another family, same history) against the same pieces: should almost never be
The negative control's rate is the false credit the measure can give; read "in meaning" beside it.

Six people, the author's and synthetic suites (LoCoMo's key is a short answer, not a quoted turn: not here). Resumable: every scored
pair is cached in logs/final-run-main/meaning-kept/scores.json.

    run_final.py stage meaning-kept (local GPU)
    uv run --no-sync python experiments/final/meaning_kept.py score     scores what is missing
    uv run --no-sync python experiments/final/meaning_kept.py report    writes experiments/final/results/MEANING_KEPT.{json,md}
"""
import argparse
import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import breakdowns as B  # noqa: E402
from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import systems_audit as S  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.why_wrong import needed  # noqa: E402

DIR = U.FINAL / "meaning-kept"
CACHE = DIR / "scores.json"
CONTROLS, SEED, MAX_TOKENS, MARGIN = 300, 20261219, 512, 24
BATCH = 256


def key(premise, hypothesis):
    return hashlib.sha256(f"{premise}\x00{hypothesis}".encode()).hexdigest()[:32]


class Windows:
    """A piece cut into windows that fit the NLI model beside a given quote (the verifier refuses any longer pair)."""

    def __init__(self):
        from src.memory.support import support_tokenizer
        self.tok = support_tokenizer()

    def length(self, text):
        return len(self.tok(text, add_special_tokens=False)["input_ids"])

    def cut(self, premise, hypothesis):
        room = MAX_TOKENS - self.length(hypothesis) - MARGIN
        if room < 64:
            return []                                    # a quote too long to test: not credited, counted
        ids = self.tok(premise, add_special_tokens=False)["input_ids"]
        step = max(32, room * 3 // 4)
        out = []
        for start in range(0, max(1, len(ids)), step):
            out.append(self.tok.decode(ids[start:start + room]))
            if start + room >= len(ids):
                break
        return [w for w in out if w.strip()]


def raw_quotes(o, turns):
    """The key's quotes for the needed turns, as written (the verifier reads text, not normalised words)."""
    return [c["quote"].strip() for c in (o.get("reference") or {}).get("citations") or []
            if c.get("turn") is not None and int(c["turn"]) in turns and B.words(c.get("quote") or "")]


def items(h):
    """[(ask, system, [(quote, in words, [premise pieces from a needed turn])], right or None)] on systems_audit's questions."""
    occ, places = E.keys(h), E.selections(h)
    obs, _, _ = U.observations((h,))
    asks = sorted({a for folder, conds in U.sources(h) if "full_default" in conds for a in U.per_question(folder)})
    out = []
    for a in asks:
        o = occ.get(a)
        if o is None or o.get("expected_abstention"):
            continue
        need = needed(o)
        if not need:
            continue
        sel = {s: B.selection(places[s], a) for s in S.SYSTEMS}
        if any(v is None for v in sel.values()):
            continue
        qs = raw_quotes(o, need)
        if not qs:
            continue
        for s in S.SYSTEMS:
            text = B.words(" \n ".join(p.get("text") or "" for p in sel[s]))
            traced = [p.get("text") or "" for p in sel[s] if R.source_turns(p) & need and (p.get("text") or "").strip()]
            right = obs.get((s, f"{h}|{a}"))
            out.append((a, s, [(q, B.words(q) in text, traced) for q in qs], None if right is None else int(right["m1"])))
    return out


def suites():
    return [(name, hs) for name, hs in S.SUITES]


def plan(w):
    """Every (premise window, quote) pair the report needs: the two controls, then the paraphrase tests."""
    tests, checks, rng = {}, {}, random.Random(SEED)
    every = {h: items(h) for _, hs in suites() for h in hs}

    def add(premises, q, into=None):
        for p in premises:
            for win in w.cut(p, q):
                (tests if into is None else into)[key(win, q)] = (win, q)

    positives = []
    for h, rows in every.items():
        for a, s, quotes, _ in rows:
            for q, exact, traced in quotes:
                if not exact:
                    add(traced, q)
                elif traced:
                    holder = [p for p in traced if B.words(q) in B.words(p)]
                    if holder:
                        positives.append((h, a, s, q, holder[0], traced))
    rng.shuffle(positives)
    controls = []
    for h, a, s, q, holder, traced in positives[:CONTROLS]:
        others = [x for b, _, quotes, _ in every[h] if U.family(f"{h}|{b}") != U.family(f"{h}|{a}") for x, _, _ in quotes]
        if not others:
            continue
        neg = others[rng.randrange(len(others))]
        add([holder], q, checks)
        add(traced, neg, checks)
        controls.append(dict(h=h, ask=a, system=s, quote=q, holder=holder, traced=traced, other=neg))
    return every, checks | tests, controls                  # the controls first: the instrument is checked before the bulk is scored


def load_cache():
    return json.loads(CACHE.read_text()) if CACHE.exists() else {}


def score():
    from src.memory.support import score_pairs
    w = Windows()
    _, pairs, _ = plan(w)
    cache = load_cache()
    todo = [(k, v) for k, v in pairs.items() if k not in cache]
    print(f"{len(pairs)} pairs, {len(pairs) - len(todo)} scored, {len(todo)} to score", flush=True)
    DIR.mkdir(parents=True, exist_ok=True)
    progress = lambda n: (DIR / "progress.json").write_text(json.dumps(dict(total=len(pairs), done=n)))   # the runner's meter
    progress(len(pairs) - len(todo))
    for i in range(0, len(todo), BATCH):
        chunk = todo[i:i + BATCH]
        for (k, _), sc in zip(chunk, score_pairs([v for _, v in chunk], device="cuda")):
            cache[k] = round(sc["entailment"], 5)
        CACHE.write_text(json.dumps(cache))
        progress(len(pairs) - len(todo) + i + len(chunk))
        print(f"scored {len(pairs) - len(todo) + i + len(chunk)} / {len(pairs)}", flush=True)


def best(w, cache, premises, q):
    vals = [cache.get(key(win, q)) for p in premises for win in w.cut(p, q)]
    if any(v is None for v in vals):
        raise RuntimeError("a pair is not scored yet: run score first")
    return max(vals, default=0.0)


def report():
    from src.api.config import settings
    th = settings.source_support_threshold
    w, cache = Windows(), load_cache()
    every, _, controls = plan(w)
    res = dict(threshold=th, verifier=f"{settings.source_support_model}@{settings.source_support_revision}")
    for name, hs in suites():
        by = defaultdict(list)
        for h in hs:
            for a, s, quotes, right in every[h]:
                words = all(e for _, e, _ in quotes)
                meaning = all(e or (traced and best(w, cache, traced, q) >= th) for q, e, traced in quotes)
                by[s].append((U.family(f"{h}|{a}"), words, meaning, right))
        cell = res[name] = {}
        for s in S.SYSTEMS:
            r = by[s]
            cell[s] = dict(questions=len(r),
                           words=S.share([(f, float(x)) for f, x, _, _ in r], "w"),
                           meaning=S.share([(f, float(m)) for f, _, m, _ in r], "m"),
                           meaning_not_words=S.share([(f, float(m)) for f, x, m, _ in r if not x], "mn"),
                           right_meaning=S.share([(f, float(g)) for f, _, m, g in r if m and g is not None], "rm"),
                           right_not_meaning=S.share([(f, float(g)) for f, _, m, g in r if not m and g is not None], "rn"))
    pos = [best(w, cache, [c["holder"]], c["quote"]) >= th for c in controls]
    neg = [best(w, cache, c["traced"], c["other"]) >= th for c in controls]
    res["controls"] = dict(n=len(controls), positive=round(sum(pos) / max(1, len(pos)), 4), negative=round(sum(neg) / max(1, len(neg)), 4))
    (U.OUT / "MEANING_KEPT.json").write_text(json.dumps(res, indent=1) + "\n")
    pct = lambda x: "—" if not x else f"{100 * x['share']:.1f}"
    md = ["# Meaning kept: the audit's words kept, with a paraphrase credited (Z4, exploratory, local NLI)", "",
          f"Verifier {res['verifier']}, threshold {th}. Controls on {res['controls']['n']} quotes: kept word for word entailed "
          f"{100 * res['controls']['positive']:.1f}%; another question's quote entailed {100 * res['controls']['negative']:.1f}% (false credit).", ""]
    for name, _ in suites():
        md += [f"## {name}", "", "| system | questions | words kept | meaning kept | meaning kept where words were not | right, meaning kept | right, not |", "|---|---|---|---|---|---|---|"]
        for s, v in res[name].items():
            md.append(f"| {s} | {v['questions']} | {pct(v['words'])} | {pct(v['meaning'])} | {pct(v['meaning_not_words'])} | {pct(v['right_meaning'])} | {pct(v['right_not_meaning'])} |")
        md.append("")
    (U.OUT / "MEANING_KEPT.md").write_text("\n".join(md))
    print("\n".join(md))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("plan", "score", "report"))
    a = ap.parse_args()
    if a.what == "plan":
        _, pairs, controls = plan(Windows())
        print(f"{len(pairs)} pairs, {len(controls)} controls")
    else:
        (score if a.what == "score" else report)()


if __name__ == "__main__":
    main()
