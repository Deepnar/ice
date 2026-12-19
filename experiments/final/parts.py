"""ICE's parts on S9, and ICE against dated vector search at 2,000 tokens: from saved prompts and grades, no model call (2026-12-16).

Parts  S9's questions were written to need each part of ICE. Every version of ICE read S9 from the same stores and was graded in full. Here, without
       the registered asks whose key names the wrong month (key_dates.py), for the versions with one part switched off and for the versions built up
       from the store's own vector search: ACC, mean prompt tokens, evidence found (anywhere / in the ten best pieces) and, against the whole system
       (ageing neutral), the paired difference in ACC per ask with a 95% interval over questions and a sign-flip p.
Small  the registered questions with at most 2,000 tokens of memory: ICE 2K minus vector 2K with and without dates, by suite, and without the
       questions about time.

    uv run --no-sync python experiments/final/parts.py      writes experiments/final/results/PARTS.{json,md}
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.key_dates import wrong_month_keys  # noqa: E402

WHOLE = "full"
OFF = ("loo_rerank", "loo_bm25", "loo_codex", "loo_gate", "loo_temporal", "loo_maintenance", "addback_summaries", "instr_relevance", "full_default")
BUILT = ("warm_vector", "add_1_bm25", "add_2_rerank", "add_3_codex", "add_7_gate", "add_9_temporal")
BESIDE = ("bare_vector", "long_context", "recent_only")


def paired(a, b):
    """*a* minus *b*, two {key: score}, per ask, with the interval and the sign-flip test over questions."""
    fams = defaultdict(list)
    for k in sorted(a.keys() & b.keys()):                  # a set's order changes per process; the interval must not
        fams[U.family(k)].append(a[k] - b[k])
    diff = lambda g: sum(map(sum, g)) / sum(map(len, g))
    return dict(asks=sum(map(len, fams.values())), questions=len(fams), diff=round(diff(list(fams.values())), 4), ci95=U.boot(fams, diff),
                p=U.sign_flip([sum(v) for v in fams.values()]))


def found(cond, occ, asks):
    """Evidence found by one version of ICE: {ask: (anywhere, in the ten best)}."""
    out = {}
    for ask in asks:
        ev, pieces = R.cited(occ[ask]), R.ranking(U.FINAL / "local-read-S9", cond, ask)
        if ev and not occ[ask].get("expected_abstention") and pieces is not None:
            s = E.score(pieces, ev)
            out[f"S9|{ask}"] = (s["found"], s["top10"])
    return out


def parts():
    bad = {k.split("|", 1)[1] for k in wrong_month_keys()}
    pq, occ = U.per_question(U.FINAL / "grade-S9"), E.keys("S9")
    asks = [a for a in pq if a not in bad]
    scores = {c: {f"S9|{a}": o["m1"] for a in asks if (o := pq[a]["outcomes"].get(c)) and o.get("m1") is not None} for c in (WHOLE, *OFF, *BUILT, *BESIDE)}
    tokens = lambda c: round(sum(v) / len(v)) if (v := [o["prompt_tokens"] for a in asks if (o := pq[a]["outcomes"].get(c)) and o.get("prompt_tokens")]) else None
    res = dict(asks=len(asks), left_out=len(pq) - len(asks), versions={})
    for c, s in scores.items():
        f = found(c, occ, asks) if c not in BESIDE else {}
        res["versions"][c] = dict(n=len(s), acc=round(sum(s.values()) / len(s), 4), tokens=tokens(c),
                                  **({} if not f else {m: round(sum(x[i] for x in f.values()) / len(f), 4) for i, m in enumerate(("found", "top10"))}),
                                  **({} if c == WHOLE else {"minus_whole": paired(s, scores[WHOLE])}))
        if f and c != WHOLE:
            whole = found(WHOLE, occ, asks)
            res["versions"][c]["found_minus_whole"] = paired({k: v[0] for k, v in f.items()}, {k: v[0] for k, v in whole.items()})
            res["versions"][c]["top10_minus_whole"] = paired({k: v[1] for k, v in f.items()}, {k: v[1] for k, v in whole.items()})
    steps = [paired(scores[b], scores[a]) | {"step": b} for a, b in zip(BUILT, BUILT[1:])]
    return res | {"steps": steps}


def small():
    out = {}
    for name, hs in (("synthetic", U.SYNTHETIC), ("private", U.PRIVATE)):
        ice, vec, time = {}, {"dates": {}, "no dates": {}}, set()
        for h in hs:
            occ = E.keys(h)
            for folder, cond, into in ((f"grade-cloud-2k-{h}", "full_b2000", ice), (f"grade-cloud-2kvec-{h}", "bare_b2000", vec["no dates"])):
                for key, v in json.loads((U.FINAL / folder / "grades.json").read_text())["graded"].items():      # verdicts only: no report.json
                    c, a = key.split("|", 1)
                    if c == cond and v.get("status") == "graded":
                        into[f"{h}|{a}"] = float(v["grade"] == "correct")
            for a, q in U.per_question(U.FINAL / f"grade-dated-{h}").items():
                o = q["outcomes"].get("bare_dated_b2000")
                if o and o.get("m1") is not None:
                    vec["dates"][f"{h}|{a}"] = o["m1"]
            time |= {f"{h}|{a}" for a, o in occ.items() if o.get("type") == "temporal"}
        out[name] = dict(ice=len(ice), time=len(time & ice.keys()))
        for d, v in vec.items():
            for cut in (False, True):
                keys = [k for k in ice if k in v and not (cut and k in time)]
                mean = lambda s: round(sum(s[k] for k in keys) / len(keys), 4)
                out[name][f"ICE 2K minus vector 2K, {d}{', without time' if cut else ''}"] = \
                    paired({k: ice[k] for k in keys}, v) | dict(ice=mean(ice), vector=mean(v))
    return out


def markdown(res):
    pc = lambda x: "—" if x is None else f"{100 * x:.1f}"
    iv = lambda t: "—" if not t else f"{100 * t['diff']:+.1f} [{100 * t['ci95'][0]:+.1f}, {100 * t['ci95'][1]:+.1f}] p {t['p']}"
    p = res["parts"]
    out = ["# ICE's parts on S9, and 2,000 tokens against 2,000 tokens", "", "Written by `experiments/final/parts.py`; do not edit by hand.", "",
           f"S9: {p['asks']} asks; {p['left_out']} with a wrong-month key left out.", "",
           "| version | n | ACC | tokens | evidence found | in ten pieces | ACC minus the whole system | found minus the whole | ten pieces minus the whole |", "|" + "---|" * 9]
    out += [f"| {c} | {v['n']} | {pc(v['acc'])} | {v['tokens']} | {pc(v.get('found'))} | {pc(v.get('top10'))} | {iv(v.get('minus_whole'))} | {iv(v.get('found_minus_whole'))} | {iv(v.get('top10_minus_whole'))} |"
            for c, v in p["versions"].items()]
    out += ["", "Built up one part at a time, each against the version before it: " + "; ".join(f"{s['step']} {iv(s)}" for s in p["steps"]) + ".", ""]
    for name, t in res["small"].items():
        out += [f"**{name}, 2,000 tokens of memory** ({t['ice']} graded, {t['time']} about time)", ""] + \
               [f"- {k}: {pc(v['ice'])} against {pc(v['vector'])}, {iv(v)} ({v['asks']} asks)" for k, v in t.items() if isinstance(v, dict)] + [""]
    return "\n".join(out) + "\n"


def main():
    res = dict(parts=parts(), small=small())
    (U.OUT / "PARTS.json").write_text(json.dumps(res, indent=1) + "\n")
    (U.OUT / "PARTS.md").write_text(markdown(res))
    print(markdown(res))


if __name__ == "__main__":
    main()
