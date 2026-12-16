"""How much of each question's evidence every system found, on full LSREP: no answering model, no judge (2026-12-16).

Why: the cloud work ended before Mem0, A-Mem and Graphiti were answered on the six people, and before A-Mem and Graphiti
were answered at the four points. Their stores and searches were finished by then, so what reached the answering model
can be scored from the saved selections for every retrieving system on every question. Exploratory: added after the
scores were known.

A question's evidence is the set of turns its answer key cites; a turn is found when a selected piece comes from it.
  found      share of the cited turns found, anywhere in the system's selection
  top 10     the same within its ten highest-ranked pieces (Mem0 and Graphiti return about ten)
  complete   share of questions with every cited turn found
Finding the turn is not holding the value: a memory system may keep a turn's gist and drop the detail asked about, so
this is not accuracy. ICE and vector search are also scored at 2,000 memory tokens, nearer to what the memory systems
return (ICE's 2,000-token selections outside FINAL's own asks were rebuilt by ice_2k.py from its full reads). Never-said questions cite nothing and are left out, as are long context and recent turns only
(not a selection). Systems are compared on the questions all of them selected for; intervals resample question families.

    uv run --no-sync python experiments/final/evidence_found.py      writes experiments/final/results/EVIDENCE_FOUND.{json,md}
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402

NAMES = ("ICE", "vector", "ICE 2K", "vector 2K", "Mem0", "A-Mem", "Graphiti")
MEASURES = ("found", "top10", "complete")


def keys(h):
    """{ask: occurrence} for every observation of the union on *h*."""
    load = lambda p: {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o for o in json.loads(p.read_text())}
    if h in U.REAL:
        return load(U.FP / h / "occurrences-union.json")
    return {**load(U.FP / h / "occurrences.json"), **R.occurrences(h)}


def selections(h):
    """{system: [(units folder, condition)]}: where *h*'s saved selections are."""
    F, Z = U.FINAL, U.Z4
    memory = {"Mem0": "mem0", "A-Mem": "amem", "Graphiti": "graphiti"}
    if h in U.REAL:
        return {"ICE": [(F / f"local-read-real-{h}", "full_default")], "vector": [(F / f"local-read-real-{h}", "bare_dated")],
                "ICE 2K": [(F / f"local-read-2kr-{h}", "full_b2000")], "vector 2K": [(F / f"local-read-dated-{h}", "bare_dated_b2000")],
                **{n: [(Z / f"local-z4-wrap-{s}-{h}", s)] for n, s in memory.items()}}
    return {"ICE": [(F / f"local-read-{h}", "full_default"), (F / f"local-read-lsrep4p-{h}", "full_default")],
            "vector": [(F / f"local-read-dated-{h}", "bare_dated"), (F / f"local-read-lsrep4p-{h}", "bare_dated")],
            "ICE 2K": [(F / f"local-read-2k-{h}", "full_b2000"), (F / f"local-read-2kr-4p-{h}", "full_b2000")],
            "vector 2K": [(F / f"local-read-dated-{h}", "bare_dated_b2000"), (F / f"local-read-dated-4p-{h}", "bare_dated_b2000")],
            **{n: [(Z / f"local-z4-wrap-{s}-{h}", s), (Z / f"local-z4-wrap4p-{s}-{h}", s)] for n, s in memory.items()}}


def score(pieces, evidence):
    got, top = set().union(*pieces) if pieces else set(), set().union(*pieces[:10]) if pieces else set()
    return dict(found=len(got & evidence) / len(evidence), top10=len(top & evidence) / len(evidence),
                complete=float(evidence <= got), pieces=len(pieces))


def collect(h):
    """({(system, "h|ask"): scores}, {"h|ask": window}, counts) for one history."""
    out, window, n = {}, {}, defaultdict(int)
    held = json.loads(U.LONG_WINDOW.read_text())
    occ, where = keys(h), selections(h)
    asks = {}
    for folder, conds in U.sources(h):
        if "full_default" in conds:
            asks.update(U.per_question(folder))
    for ask, q in asks.items():
        o = occ.get(ask)
        if o is None:
            raise SystemExit(f"{h} {ask}: no answer key")
        ev = R.cited(o)
        if not ev or o.get("expected_abstention"):
            n["no evidence to find"] += 1
            continue
        for s, places in where.items():
            p = next((p for u, c in places if (p := R.ranking(u, c, ask)) is not None), None)
            if p is None:
                n[f"no selection: {s}"] += 1
            else:
                out[(s, f"{h}|{ask}")] = score(p, ev)
        window[f"{h}|{ask}"] = held.get(f"{h}|{ask}", (None, q.get("window")))[1]
    return out, window, dict(n)


def table(obs, questions):
    both = [k for k in questions if all((s, k) in obs for s in NAMES)]
    rows = {}
    for s in NAMES:
        mean = lambda m: round(sum(obs[(s, k)][m] for k in both) / len(both), 4)
        fams = defaultdict(list)
        for k in both:
            fams[U.family(k)].append(obs[(s, k)]["found"])
        avg = lambda g: sum(map(sum, g)) / sum(map(len, g))
        rows[s] = dict({m: mean(m) for m in MEASURES}, found_ci95=U.boot(fams, avg), pieces=sorted(obs[(s, k)]["pieces"] for k in both)[len(both) // 2])
        if s != "ICE":
            rows[s]["ice_minus"] = {m: U.versus(obs, both, s, m) for m in ("found", "top10")}
    return dict(questions=len(both), left_out=len(questions) - len(both), families=len({U.family(k) for k in both}), systems=rows)


def four_points(obs, hs):
    """Evidence found at the four points (points-map.json, as union.py): every question introduced by then, and the first point's questions followed,
    always the same questions for every system. The memory systems' four-point answers were mostly never graded; their searches all ran."""
    at = {sh: {} for sh in U.SHARES}
    for h in hs:
        for sh, by in json.loads((U.FP / h / "points-map.json").read_text()).items():
            at[sh].update({f"{h}|{fam}": f"{h}|{ask}" for fam, ask in by.items()})
    has = lambda k: all((s, k) in obs for s in NAMES)
    share = lambda s, ks: round(sum(obs[(s, k)]["found"] for k in ks) / len(ks), 4)
    then = {sh: [k for k in at[sh].values() if has(k)] for sh in U.SHARES}
    same = [f for f in at["25"] if all(f in at[sh] and has(at[sh][f]) for sh in U.SHARES)]
    return dict(questions={sh: len(then[sh]) for sh in U.SHARES}, followed=len(same),
                every={s: {sh: share(s, then[sh]) for sh in U.SHARES} for s in NAMES},
                same={s: {sh: share(s, [at[sh][f] for f in same]) for sh in U.SHARES} for s in NAMES})


def right_when_found(obs, hs):
    """{system: {all / part / none of the evidence found: (answers, share right)}} where the answers were graded."""
    graded, out = U.observations(hs)[0], {}
    for s in NAMES:
        groups = defaultdict(list)
        for (name, k), r in obs.items():
            if name == s and k.split("|")[0] in hs and (s, k) in graded:
                groups["all" if r["found"] == 1 else "none" if r["found"] == 0 else "part"].append(graded[(s, k)]["m1"])
        if groups:
            out[s] = {g: (len(v), round(sum(v) / len(v), 4)) for g, v in groups.items()}
    return out


def markdown(res):
    pc, out = lambda x: f"{100 * x:.1f}", ["# Evidence found on full LSREP, every retrieving system", "",
        "Written by `experiments/final/evidence_found.py`; do not edit by hand. Share of the turns a question's answer key cites that reached the",
        "answering model's prompt. No answering model and no judge. Not accuracy: finding a turn is not holding the value asked for. Exploratory.", ""]
    d = lambda x: f"{100 * x['diff']:+.1f} [{100 * x['ci95'][0]:+.1f}, {100 * x['ci95'][1]:+.1f}]"
    for name, t in res["suites"].items():
        out += [f"## {name}", "", f"{t['questions']} questions, {t['families']} families, every system on each"
                + (f"; {t['left_out']} left out because a system has no saved selection" if t["left_out"] else "") + ".", "",
                "| system | found | 95% (families) | in the top 10 pieces | all of it found | pieces (median) | ICE minus, found | ICE minus, top 10 |",
                "|---|---|---|---|---|---|---|---|"]
        for s, r in t["systems"].items():
            v = r.get("ice_minus")
            out.append(f"| {s} | {pc(r['found'])} | {pc(r['found_ci95'][0])} … {pc(r['found_ci95'][1])} | {pc(r['top10'])} | {pc(r['complete'])} | "
                       f"{r['pieces']} | {d(v['found']) if v else '—'} | {d(v['top10']) if v else '—'} |")
        out.append("")
    out += ["## Evidence found at the four points", ""]
    for name, t in res["four_points"].items():
        out += [f"**{name}.** Every question introduced by then (" + " / ".join(str(t["questions"][p]) for p in U.SHARES) + f"), then the first point's questions followed ({t['followed']}).", "",
                "| system | 25% | 50% | 75% | 100% | same questions: 25% | 50% | 75% | 100% |", "|" + "---|" * 9]
        out += [f"| {s} | " + " | ".join(pc(t[w][s][p]) for w in ("every", "same") for p in U.SHARES) + " |" for s in NAMES] + [""]
    out += ["## Right answers by how much of the evidence was found", "",
            "Every graded answer of each system (so the memory systems only where they were graded). The measure means something because answers",
            "are right far more often when the evidence was found; it is not accuracy, because a found turn can still have lost the detail.", "",
            "| suite | system | all found: answers, right | part found | none found |", "|---|---|---|---|---|"]
    for name, by in res["right_when_found"].items():
        for s, g in by.items():
            out.append(f"| {name} | {s} | " + " | ".join(f"{g[x][0]}, {pc(g[x][1])}" if x in g else "—" for x in ("all", "part", "none")) + " |")
    out.append("")
    out += ["## Per history, evidence found", "", "| history | questions | " + " | ".join(NAMES) + " |", "|" + "---|" * (len(NAMES) + 2)]
    out += [f"| {h} | {t['questions']} | " + " | ".join(pc(t["systems"][s]["found"]) for s in NAMES) + " |" for h, t in res["histories"].items()]
    return "\n".join(out) + "\n"


def main():
    obs, window, counts = {}, {}, {}
    for h in U.REAL + U.PRIVATE + U.SYNTHETIC:                  # S8 stands beside S1, outside the totals
        o, w, n = collect(h)
        obs.update(o)
        window.update(w)
        counts[h] = n
    of = lambda hs, w=None: [k for k, x in window.items() if k.split("|")[0] in hs and (w is None or x == w)]
    real, every = U.REAL + U.PRIVATE, U.REAL + U.PRIVATE + U.SYNTHETIC
    suites = {"six people": of(U.REAL), "private": of(U.PRIVATE), "synthetic": of(U.SYNTHETIC), "real people (six + private)": of(real),
              "real people, evidence inside 256K": of(real, "in"), "real people, evidence beyond 256K": of(real, "out"), "synthetic, evidence beyond 256K": of(U.SYNTHETIC, "out"),
              "all 19 histories": of(every)}
    groups = {"six people": U.REAL, "private": U.PRIVATE, "real people (six + private)": real, "synthetic": U.SYNTHETIC, "all 19 histories": every}
    res = dict(four_points={n: four_points(obs, hs) for n, hs in groups.items()}, suites={n: table(obs, ks) for n, ks in suites.items()}, histories={h: table(obs, of((h,))) for h in every}, counts=counts,
               right_when_found={n: right_when_found(obs, hs) for n, hs in (("six people", U.REAL), ("private", U.PRIVATE), ("synthetic", U.SYNTHETIC))})
    (U.OUT / "EVIDENCE_FOUND.json").write_text(json.dumps(res, indent=1) + "\n")
    (U.OUT / "EVIDENCE_FOUND.md").write_text(markdown(res))
    print(markdown(res))
    print(json.dumps(counts))


if __name__ == "__main__":
    main()
