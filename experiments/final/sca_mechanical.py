"""SCA with the claim check's "invented" flags judged mechanically — every flag, every rule, no model call to
the cloud (maintainer, 2026-12-01).

The claim check calls stated claims invented (ALL_RESULTS D2: 94 of 105 decidable flags stated), and the
LLM re-check of the flags failed its validation (pre-registration revision 22: 18 of 94 cleared). The
decision: claims the check ACCEPTED count as supported (the human labels found them stated 250 times of
251); each FLAGGED claim is judged by mechanical rules, each validated on the human labels, giving a band:

  judged      every flag real (the pipeline's SCA — the floor)
  details     sca_recheck's rule: every quoted value, multi-word proper name and number in the text
  pairs       ≥ PAIR_SHARE of the claim's word pairs in the text (citations in [] dropped)
  pairs+ent   pairs, and no GLiNER entity of the claim missing from the text
  nli         DeBERTa-v3-large MNLI entailment ≥ NLI_HIGH by one of the claim's NLI_PASSAGES nearest passages
  safe        details OR nli (the two rules that cleared ≤1 real invention on the labels)
  core        no flag real (correct and current — the ceiling)

and one estimate: each flag counted real with the probability the human labels give for its stratum (cleared
by `safe` or not; Beta(½,½)-smoothed), an answer correct and current counting Π(1 − p) over its flags —
pre-registration revision 22's D3 calibration with a better stratifier; interval: the labels resampled.

"The text" is the conversation up to the question's checkpoint; nearest passages by grade.py's own
embeddings (cached in each grade folder). Models load from the local Hugging Face cache only.

    uv run --no-sync python experiments/final/sca_mechanical.py
features cached in logs/final-run-main/sca-mechanical-features.jsonl (resumable); writes
logs/final-run-main/sca-mechanical.{json,md} (read by all_results.py, Part D3).
"""
import bisect
import collections
import hashlib
import json
import os
import random
import re
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final.claim_match import GLINER, LABELS, NLI, STOP, WORD, local_snapshot  # noqa: E402
from experiments.final.sca_recheck import FINAL, MAIN, SUITES, SYSTEMS, Z4, details  # noqa: E402
from experiments.z2 import scoring as S  # noqa: E402

FEATURES = FINAL / "sca-mechanical-features.jsonl"
PAIR_SHARE, NLI_HIGH, NLI_PASSAGES = 0.6, 0.9, 6
RULES = ("judged", "details", "pairs", "pairs+ent", "nli", "safe", "core")
CHECKPOINT = re.compile(r"@(\d+)#")
RESAMPLES, SEED = 2000, 0


def sha(*parts):
    return hashlib.sha256("\x1f".join(map(str, parts)).encode()).hexdigest()[:24]


def pairs(text):
    w = WORD.findall(text.lower())
    return {" ".join(w[i:i + 2]) for i in range(len(w) - 1) if not (w[i] in STOP and w[i + 1] in STOP)}


PARTS = "S9"     # S9's parts test: every condition graded in grade-S9 (leave-one-out, build-up ladder, add-backs)
LADDER = ("warm_vector", "add_1_bm25", "add_2_rerank", "add_3_codex", "add_7_gate", "add_9_temporal", "full")


def sources(h, every=False):
    """Grade folders and the conditions SCA reads in them; *every*: all conditions of FINAL's folder."""
    return [(FINAL / f"grade-{h}", None if every else MAIN)] + [(Z4 / f"grade-z4-{s}-{h}", (s,)) for s in SYSTEMS]


def flags(h):
    """{(grade dir, claim, checkpoint)} — every flag on an answer SCA is computed from (S9: every condition,
    for the parts test)."""
    asks = set(json.loads((FINAL / f"grade-{h}" / "report.json").read_text())["scoring"]["per_question"])
    out = set()
    for d, conds in sources(h, every=h == PARTS):
        for k, g in json.loads((d / "grades.json").read_text())["graded"].items():
            cond, ask = k.split("|", 1)
            if (conds is None or cond in conds) and ask in asks and g.get("status") == "graded":
                cp = int(CHECKPOINT.search(ask).group(1))
                out |= {(d, c, cp) for c, v in (g.get("claims") or {}).items() if v == "confirmed_invented"}
    return out


def claim_vectors(d):
    """grade.py's own claim embeddings for a folder ({claim: unit vector}); the cache's digest is checked."""
    import numpy as np
    g = json.loads((d / "grades.json").read_text())["graded"]
    texts = sorted({c for r in g.values() if r.get("status") == "graded" for c in (r.get("unsupported_claims") or [])})
    saved = np.load(d / "claim-vectors.npz")
    if str(saved["digest"]) != hashlib.sha256("\n".join(texts).encode()).hexdigest():
        raise SystemExit(f"{d}: claim-vectors.npz does not match its grades — re-embed needed")
    v = saved["vectors"]
    v = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-12)
    return dict(zip(texts, v))


def compute(say=print, work=None):
    """Features of every flag not yet in the cache, history by history (appended as they are made). *work*: {history:
    (its flags, the passage cache to read)} for grade folders outside FINAL's and Z4's (sca_union.py)."""
    import numpy as np
    import torch
    from gliner import GLiNER
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    from experiments.final.sca_recheck import Conversation
    from experiments.z2 import questions as Q
    from experiments.z2.ledger import load_history
    done = set()
    if FEATURES.exists():
        done = {json.loads(line)["id"] for line in FEATURES.read_text().splitlines() if line.strip()}
    device = "cuda" if torch.cuda.is_available() else "cpu"
    ner = nli = tok = None
    work = work or {h: (flags(h), FINAL / f"grade-{h}" / "claim-passages.npz") for hs in SUITES.values() for h in hs}
    for h in sorted(work):
        todo = sorted((d, c, cp) for d, c, cp in work[h][0] if sha(d.name, c, cp) not in done)
        if not todo:
            continue
        if ner is None:
            ner = GLiNER.from_pretrained(GLINER).to(device)
            path = local_snapshot(NLI)
            tok = AutoTokenizer.from_pretrained(path)
            nli = AutoModelForSequenceClassification.from_pretrained(path).to(device).eval()
            if device == "cuda":
                nli = nli.half()
            entail = next(i for i, l in nli.config.id2label.items() if l.lower().startswith("entail"))
        say(f"{h}: {len(todo)} flags")
        conv = Conversation(h)
        rows, vectors = Q.passage_index(load_history(h), cache=work[h][1])
        vectors = np.asarray(vectors)
        vectors = vectors / (np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-12)
        turns = [t for t, _, _ in rows]
        words_upto = {}
        vec = {}
        with FEATURES.open("a") as out:
            for n, (d, claim, cp) in enumerate(todo):
                if d not in vec:
                    vec[d] = claim_vectors(d)
                raw = conv.upto(cp)
                if cp not in words_upto:
                    words_upto[cp] = " ".join(WORD.findall(raw))
                text = words_upto[cp]
                bare = re.sub(r"\[[^\]]*\]", "", claim)
                g = pairs(bare)
                det = details(claim)
                ents = [e["text"] for e in ner.predict_entities(bare, LABELS, threshold=0.5)] if bare.strip() else []
                end = bisect.bisect_right(turns, cp)
                near = np.argsort(-(vectors[:end] @ vec[d][claim]))[:NLI_PASSAGES] if end else []
                best = 0.0
                if len(near):
                    with torch.no_grad():
                        x = tok([rows[i][2] for i in near], [bare] * len(near), truncation="only_first", max_length=512,
                                padding=True, return_tensors="pt").to(device)
                        best = float(torch.softmax(nli(**x).logits.float(), -1)[:, entail].max())
                out.write(json.dumps(dict(
                    id=sha(d.name, claim, cp), dir=d.name, claim=claim, cp=cp,
                    details_ok=bool(det) and all(x in raw for x in det), has_details=bool(det),
                    pair_share=round(sum(x in text for x in g) / len(g), 4) if g else 0.0,
                    entities=len(ents), entities_ok=all(" ".join(WORD.findall(e.lower())) in text for e in ents),
                    entailment=round(best, 4))) + "\n")
                if n % 500 == 499:
                    out.flush()
                    say(f"  {h}: {n + 1}/{len(todo)}")


def cleared(f, rule):
    nli_ok = f["entailment"] >= NLI_HIGH
    return {"judged": False, "core": True, "details": f["details_ok"], "pairs": f["pair_share"] >= PAIR_SHARE,
            "pairs+ent": f["pair_share"] >= PAIR_SHARE and f["entities_ok"], "nli": nli_ok,
            "safe": f["details_ok"] or nli_ok}[rule]


def labelled(feats):
    """[(feature row, human label)] for the human sample's decidable flags (same features as every flag)."""
    from experiments.final.all_results import human_check
    key, items, verdicts = human_check()
    by = {(f["dir"], f["claim"], f["cp"]): f for f in feats.values()}
    out = []
    for i, k in key.items():
        graded = json.loads((FINAL / f"grade-{k['history']}" / "grades.json").read_text())["graded"][k["key"]]
        cp = int(CHECKPOINT.search(k["key"]).group(1))
        for n, v in enumerate(k["claim_verdicts"]):
            lab = ((verdicts.get(i) or {}).get("claims") or {}).get(str(n))
            if v != "confirmed_invented" or lab not in ("stated", "not_stated"):
                continue
            shown = items[i]["claims"][n]["text"]
            claim = shown if shown in graded["unsupported_claims"] else next(
                c for c in graded["unsupported_claims"] if c.startswith(shown[:60]))
            f = by.get((f"grade-{k['history']}", claim, cp))
            if f:
                out.append((f, lab))
    return out


def p_real(labels, rule="safe"):
    """P(real invention) for flags the rule clears and for those it keeps, Beta(½,½)-smoothed."""
    out = {}
    for side in (True, False):
        xs = [lab for f, lab in labels if cleared(f, rule) == side]
        out[side] = (sum(lab == "not_stated" for lab in xs) + 0.5) / (len(xs) + 1)
    return out


def answers(feats):
    """{suite: {cond: [(correct and current, [flag features], "h|ask")]}}."""
    by = {f["id"]: f for f in feats.values()}
    res = {}
    for suite, hs in SUITES.items():
        res[suite] = collections.defaultdict(list)
        for h in hs:
            asks = set(json.loads((FINAL / f"grade-{h}" / "report.json").read_text())["scoring"]["per_question"])
            for d, conds in sources(h):
                for k, g in json.loads((d / "grades.json").read_text())["graded"].items():
                    cond, ask = k.split("|", 1)
                    if cond not in conds or ask not in asks:
                        continue
                    o = S.outcome(g)
                    if o is None:
                        continue
                    cp = int(CHECKPOINT.search(ask).group(1))
                    fl = [by[sha(d.name, c, cp)] for c, v in (g.get("claims") or {}).items() if v == "confirmed_invented"]
                    res[suite][cond].append((bool(o["m1"] and not o["outdated"]), fl, f"{h}|{ask}"))
    return res


def parts(feats, p, draws):
    """S9's parts test on SCA: per condition the rules and the estimate; paired tests (safe, pairs, core) for
    each part removed against `full` (the pre-registered reference) and each build-up step against the one
    before."""
    by = {f["id"]: f for f in feats.values()}
    asks = set(json.loads((FINAL / f"grade-{PARTS}" / "report.json").read_text())["scoring"]["per_question"])
    d = FINAL / f"grade-{PARTS}"
    rows, outs = collections.defaultdict(list), {}
    for k, g in json.loads((d / "grades.json").read_text())["graded"].items():
        cond, ask = k.split("|", 1)
        o = S.outcome(g) if ask in asks else None
        if o is None:
            continue
        cp = int(CHECKPOINT.search(ask).group(1))
        fl = [by[sha(d.name, c, cp)] for c, v in (g.get("claims") or {}).items() if v == "confirmed_invented"]
        core = bool(o["m1"] and not o["outdated"])
        rows[cond].append((core, fl, f"{PARTS}|{ask}"))
        outs[(cond, f"{PARTS}|{ask}")] = {r: core and all(cleared(f, r) for f in fl) for r in RULES}
    est = _estimator(rows)
    table = {}
    for cond, rs in sorted(rows.items()):
        vals = sorted(est(rs, q) for q in draws)
        table[cond] = dict(answers=len(rs), **{r: round(sum(core and all(cleared(f, r) for f in fl)
                                                            for core, fl, _ in rs) / len(rs), 4) for r in RULES},
                           estimate=round(est(rs, p), 4),
                           estimate_ci95=[round(vals[int(0.025 * len(vals))], 4), round(vals[int(0.975 * len(vals)) - 1], 4)])
    keys = sorted({a for _, a in outs})
    tests = {}
    for c in sorted(rows):
        if c.startswith("loo_") or c in ("addback_summaries", "instr_relevance", "full_default"):
            tests[f"{c} vs full"] = {r: S.compare(S.paired(outs, c, "full", r, keys)) for r in ("safe", "pairs", "core")}
    for a, b in zip(LADDER, LADDER[1:]):
        if a in rows and b in rows:
            tests[f"{b} vs {a}"] = {r: S.compare(S.paired(outs, b, a, r, keys)) for r in ("safe", "pairs", "core")}
    return dict(conditions=table, tests=tests)


def summarise(feats):
    labels = labelled(feats)
    validation = {r: dict(stated_cleared=sum(cleared(f, r) for f, lab in labels if lab == "stated"),
                          stated=sum(lab == "stated" for _, lab in labels),
                          real_cleared=sum(cleared(f, r) for f, lab in labels if lab == "not_stated"),
                          real=sum(lab == "not_stated" for _, lab in labels)) for r in RULES}
    p = p_real(labels)
    rng = random.Random(SEED)
    draws = [p_real([labels[rng.randrange(len(labels))] for _ in labels]) for _ in range(RESAMPLES)]
    res = dict(rules=list(RULES), pair_share=PAIR_SHARE, nli_high=NLI_HIGH, validation=validation,
               p_real={"cleared": round(p[True], 4), "kept": round(p[False], 4)}, labelled=len(labels), suites={})
    for suite, conds in answers(feats).items():
        est = _estimator(conds)
        res["suites"][suite] = {}
        outs = {}
        for cond, rows in conds.items():
            rates = {r: round(sum(core and all(cleared(f, r) for f in fl) for core, fl, _ in rows) / len(rows), 4)
                     for r in RULES}
            vals = sorted(est(rows, q) for q in draws)
            res["suites"][suite][cond] = dict(answers=len(rows), flags=sum(len(fl) for _, fl, _ in rows), **rates,
                                              estimate=round(est(rows, p), 4),
                                              estimate_ci95=[round(vals[int(0.025 * len(vals))], 4),
                                                             round(vals[int(0.975 * len(vals)) - 1], 4)])
            for core, fl, ask in rows:
                outs[(cond, ask)] = {r: core and all(cleared(f, r) for f in fl) for r in RULES}
        asks = sorted({a for _, a in outs})
        res["suites"][suite]["ice_vs"] = {
            f"{b} · {r}": S.compare(S.paired(outs, "full_default", b, r, asks))
            for b in ("bare_vector", "long_context") for r in ("judged", "safe", "pairs", "core")}
    res["s9_parts"] = parts(feats, p, draws)
    return res


def _estimator(rows_by_cond):
    """est(rows, p) — Π(1 − P) per answer, from each answer's count of flags `safe` clears and keeps
    (precomputed once per row list, so the 2,000 resamples are cheap)."""
    counts = {}
    for rs in rows_by_cond.values():
        counts[id(rs)] = [(core, sum(cleared(f, "safe") for f in fl), sum(not cleared(f, "safe") for f in fl))
                          for core, fl, _ in rs]

    def est(rs, q):
        c = counts[id(rs)]
        return sum(core * (1 - q[True]) ** nc * (1 - q[False]) ** nk for core, nc, nk in c) / len(c)
    return est


def _prod(xs):
    out = 1.0
    for x in xs:
        out *= x
    return out


def pct(x):
    return "—" if x is None else f"{100 * x:.1f}"


def markdown(res):
    v, p = res["validation"], res["p_real"]
    lines = ["# SCA with the flagged claims judged mechanically (every flag; no model call to the cloud)", "",
             "Accepted claims count as supported; each claim the check flagged as invented is cleared or kept by a "
             "rule. Rules checked on the human sample's decidable flags (same features):", "",
             "| rule | stated flags cleared | real inventions cleared |", "|---|---|---|"]
    lines += [f"| {r} | {v[r]['stated_cleared']} / {v[r]['stated']} | {v[r]['real_cleared']} / {v[r]['real']} |" for r in RULES]
    lines += ["", f"Estimate: a flag the `safe` rule clears is real with P = {p['cleared']:.3f}, one it keeps with "
              f"P = {p['kept']:.3f} (from {res['labelled']} labelled flags, Beta(½,½)); an answer correct and current "
              "counts Π(1 − P) over its flags. Interval: the labels resampled.", ""]
    for suite, conds in res["suites"].items():
        lines += [f"## {suite}", "", "| condition | answers | flags | " + " | ".join(f"SCA {r}" for r in RULES)
                  + " | SCA estimate | 95% interval |", "|" + "---|" * (len(RULES) + 5)]
        for c, x in conds.items():
            if c == "ice_vs":
                continue
            lines.append(f"| {c} | {x['answers']} | {x['flags']} | " + " | ".join(pct(x[r]) for r in RULES)
                         + f" | **{pct(x['estimate'])}** | {pct(x['estimate_ci95'][0])} … {pct(x['estimate_ci95'][1])} |")
        lines += ["", "| ICE vs · rule | pairs | difference | 95% interval | McNemar p |", "|---|---|---|---|---|"]
        for k, t in conds["ice_vs"].items():
            if t.get("pairs"):
                ci = t.get("ci95")
                lines.append(f"| {k} | {t['pairs']} | {t['diff'] * 100:+.1f} | "
                             f"{'—' if not ci else f'{ci[0] * 100:+.1f} … {ci[1] * 100:+.1f}'} | {t['p']:.3g} |")
        lines.append("")
    sp = res.get("s9_parts")
    if sp:
        lines += [f"## S9 parts test on SCA ({PARTS}, every condition)", "",
                  "| condition | answers | " + " | ".join(f"SCA {r}" for r in RULES) + " | SCA estimate | 95% interval |",
                  "|" + "---|" * (len(RULES) + 4)]
        for c, x in sp["conditions"].items():
            lines.append(f"| {c} | {x['answers']} | " + " | ".join(pct(x[r]) for r in RULES)
                         + f" | **{pct(x['estimate'])}** | {pct(x['estimate_ci95'][0])} … {pct(x['estimate_ci95'][1])} |")
        lines += ["", "| comparison | rule | pairs | difference | 95% interval | McNemar p |", "|---|---|---|---|---|---|"]
        for k, rs in sp["tests"].items():
            for r, t in rs.items():
                if t.get("pairs"):
                    ci = t.get("ci95")
                    lines.append(f"| {k} | {r} | {t['pairs']} | {t['diff'] * 100:+.1f} | "
                                 f"{'—' if not ci else f'{ci[0] * 100:+.1f} … {ci[1] * 100:+.1f}'} | {t['p']:.3g} |")
        lines.append("")
    return "\n".join(lines) + "\n"


def main():
    compute()
    feats = {}
    for line in FEATURES.read_text().splitlines():
        if line.strip():
            f = json.loads(line)
            feats[f["id"]] = f
    res = summarise(feats)
    (FINAL / "sca-mechanical.json").write_text(json.dumps(res, indent=1) + "\n")
    (FINAL / "sca-mechanical.md").write_text(markdown(res))
    print(FINAL / "sca-mechanical.md")


if __name__ == "__main__":
    main()
