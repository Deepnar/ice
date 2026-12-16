"""SCA on full LSREP (UNION.md's observations) with the claim check's "invented" flags judged mechanically.

UNION.md's SCA takes every raw flag as a real invention; people found 94 of 105 such flags stated in the conversation
(ALL_RESULTS D2). sca_mechanical.py answers that for FINAL's and Z4's grades; this is the same rules, features and
human labels on every grade folder the union reads: the dated baselines, the four points, the six people, and Mem0's
four points on the private histories (revision 36 promises the rule before any strict score of the six is printed).

  judged    every flag real (UNION.md's SCA, the floor)        safe   flags cleared by details or entailment
  core      no flag real (right and current, the ceiling)      pairs  flags cleared by shared word pairs
  estimate  each flag real with the labels' probability for its kind, so an answer counts the product of (1 - p)

The labels come from the human sample of FINAL's answers (synthetic and private). The six people's own labels (human_sample.py agree-six) give a
second estimate for them, printed apart as six_own_labels.

    uv run --no-sync python experiments/final/sca_union.py      features cached beside sca_mechanical's; no cloud call
writes experiments/final/results/SCA_UNION.{json,md}
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import sca_mechanical as M  # noqa: E402
from experiments.final import union as U  # noqa: E402

SHOWN = ("judged", "safe", "pairs", "core")


def rows(histories):
    """(system, "h|ask", folder, verdict) for every union observation, the last folder winning as in union.observations."""
    whole, out = U.four_points_done(histories), {}
    for h in histories:
        for folder, conds in U.sources(h):
            if folder.name.startswith("grade-z44p-") and U.OWN[conds[0]] not in whole:
                continue
            asks = U.per_question(folder)
            if not asks:
                continue
            graded = json.loads((folder / "grades.json").read_text())["graded"]
            for ask, q in asks.items():
                for c in conds:
                    o = q["outcomes"].get(c)
                    if o and o.get("m1") is not None:
                        out[(U.OWN[c], f"{h}|{ask}")] = (folder, graded[f"{c}|{ask}"], o)
    return out


def flagged(ask, folder, verdict):
    cp = int(M.CHECKPOINT.search(ask).group(1))
    return [(folder, c, cp) for c, v in (verdict.get("claims") or {}).items() if v == "confirmed_invented"]


def work():
    out = {}
    for hs in U.SUITES.values():
        for h in hs:
            fl = {f for (_, k), (d, v, _) in rows((h,) if h in U.REAL else hs).items() if k.startswith(h + "|") for f in flagged(k, d, v)}
            cache = U.FINAL / (f"grade-real-{h}" if h in U.REAL else f"grade-{h}") / "claim-passages.npz"
            out[h] = (fl, cache)
    return out


def scored(histories, by, p):
    """{(system, key): {rule: 0/1, estimate: 0..1}}; *judged* must equal the union's own SCA on every answer."""
    out = {}
    for (s, k), (d, v, o) in rows(histories).items():
        fl = [by[M.sha(f.name, c, cp)] for f, c, cp in flagged(k, d, v)]
        core = bool(o["m1"] and not o["outdated"])
        x = {r: float(core and all(M.cleared(f, r) for f in fl)) for r in SHOWN}
        if x["judged"] != float(o["m2"]):
            raise SystemExit(f"{s} {k}: SCA from the flags {x['judged']} is not the union's {o['m2']}")
        x["estimate"] = float(core)
        for f in fl:
            x["estimate"] *= 1 - p[M.cleared(f, "safe")]
        out[(s, k)] = x
    return out


def six_labels(feats):
    """{grader: [(feature row, label)]}: each grader's labels on the six people's flags (human_sample.py agree-six)."""
    from experiments.final.human_sample import SIX_OUT, read_six
    by, key, out = {(f["dir"], f["claim"], f["cp"]): f for f in feats.values()}, json.loads((SIX_OUT / "key.json").read_text()), {}
    shown = {it["id"]: it for it in json.loads((SIX_OUT / "grader-1.json").read_text())["items"]}
    for who in ("grader-1", "grader-2"):
        path = SIX_OUT / f"{who}-verdicts.json"
        if not path.exists():
            return {}
        filled, out[who] = read_six(path), []
        for i, k in key.items():
            for n, v in enumerate(k["claim_verdicts"]):
                lab = (filled[i].get("claims") or {}).get(str(n))
                if v == "confirmed_invented" and lab in ("stated", "not_stated"):
                    f = by.get((f"grade-real-{k['history']}", shown[i]["claims"][n]["claim"], int(M.CHECKPOINT.search(k["key"]).group(1))))
                    if f is None:
                        raise SystemExit(f"{i} claim {n}: no feature row")
                    out[who].append((f, lab))
    return out


def table(obs, keys):
    res = {}
    for s in U.SYSTEMS:
        mine = [k for k in keys if (s, k) in obs]
        if mine:
            res[s] = dict(observations=len(mine), **{r: round(sum(obs[(s, k)][r] for k in mine) / len(mine), 4) for r in (*SHOWN, "estimate")})
            if s != "ICE":
                res[s]["ice_minus"] = {r: U.versus(obs, keys, s, r) for r in ("judged", "safe", "estimate", "core")}
    return res


def markdown(res):
    pc, lines = lambda x: f"{100 * x:.1f}", ["# SCA on full LSREP, the claim flags judged mechanically", "",
        "Written by `experiments/final/sca_union.py`; do not edit by hand. SCA = right, current and nothing invented. The claim check calls stated",
        "claims invented, so SCA is shown from its floor (every flag real) to its ceiling (no flag real), with an estimate between them.", "",
        f"Estimate: a flag the safe rule clears is real with P = {res['p_real']['cleared']:.3f}, one it keeps with P = {res['p_real']['kept']:.3f} "
        f"({res['labelled']} flags labelled by a person, none from the six people).", ""]
    for name, t in res["suites"].items():
        lines += [f"## {name}", "", "| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |", "|---|---|---|---|---|---|---|"]
        lines += [f"| {s} | {r['observations']} | " + " | ".join(pc(r[x]) for x in (*SHOWN, "estimate")) + " |" for s, r in t.items()]
        lines += ["", "| ICE minus | floor | safe rule | estimate | ceiling |", "|---|---|---|---|---|"]
        for s, r in t.items():
            if "ice_minus" in r:
                d = lambda x: "—" if not x or not x["ci95"] else f"{100 * x['diff']:+.1f} [{100 * x['ci95'][0]:+.1f}, {100 * x['ci95'][1]:+.1f}]"
                lines.append(f"| {s} | " + " | ".join(d(r["ice_minus"][x]) for x in ("judged", "safe", "estimate", "core")) + " |")
        lines.append("")
    if res["six_own_labels"]:
        lines += ["## six people, the estimate with their own labels", "", "Each grader's decided labels on the six people's flags; cant_tell is left out. The graders saw the closest passages, not the whole chat, so",
                  "not_stated can also mean not shown.", "", "| labels | flags decided | P real, cleared | P real, kept | ICE | vector | long context | ICE minus vector | ICE minus long |", "|---|---|---|---|---|---|---|---|---|"]
        for who, r in res["six_own_labels"].items():
            t, g = r["systems"], lambda s: "{:+.1f} [{:+.1f}, {:+.1f}]".format(*[100 * x for x in (t[s]["ice_minus"]["estimate"]["diff"], *t[s]["ice_minus"]["estimate"]["ci95"])])
            lines.append(f"| {who} | {r['labelled']} | {r['p_real']['cleared']} | {r['p_real']['kept']} | " + " | ".join(pc(t[s]["estimate"]) for s in ("ICE", "vector", "long context"))
                         + f" | {g('vector')} | {g('long context')} |")
    return "\n".join(lines) + "\n"


def main():
    M.compute(say=lambda x: print(x, flush=True), work=work())
    feats = {}
    for line in M.FEATURES.read_text().splitlines():
        if line.strip():
            f = json.loads(line)
            feats[f["id"]] = f
    labels = M.labelled(feats)
    p = M.p_real(labels)
    res = dict(p_real={"cleared": round(p[True], 4), "kept": round(p[False], 4)}, labelled=len(labels), suites={})
    groups = dict(U.SUITES, **{"real people (six + private)": U.REAL + U.PRIVATE, "all 19 histories": U.REAL + U.PRIVATE + U.SYNTHETIC})
    per = {name: scored(hs, feats, p) for name, hs in U.SUITES.items()}
    for name, hs in groups.items():
        obs = per.get(name) or {k: v for n in U.SUITES for k, v in per[n].items() if k[1].split("|")[0] in hs and k[0] in U.LED}
        res["suites"][name] = table(obs, sorted({k for _, k in obs}))
    res["six_own_labels"] = {}
    for who, labs in six_labels(feats).items():
        q = M.p_real(labs)
        obs = scored(U.REAL, feats, q)
        res["six_own_labels"][who] = dict(labelled=len(labs), p_real={"cleared": round(q[True], 4), "kept": round(q[False], 4)},
                                          systems=table(obs, sorted({k for _, k in obs})))
    (U.OUT / "SCA_UNION.json").write_text(json.dumps(res, indent=1) + "\n")
    (U.OUT / "SCA_UNION.md").write_text(markdown(res))
    print(markdown(res))


if __name__ == "__main__":
    main()
