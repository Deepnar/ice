"""Full LSREP: every observation counted, as LSREP's first paper counted them (pre-registration revision 38).

An observation is one question family asked at one checkpoint: one answer, one grade. The first paper's 1,211
observations repeated 219 probes and all entered its aggregate; so do these. Per history the observations are FINAL's
asks and the four points' asks (experiments/final/four_points.py), each family at each checkpoint once, every system on
the same observations; the six people (revision 36) have both sets from the start. Intervals and paired differences
resample whole families (the first paper's probe-clustered interval), so a family asked more often adds observations,
not independent evidence; the number of families is shown beside the number of observations.

Systems and where their grades are (logs/final-run-main, logs/z4-run-main), by the union's names:
  ICE          full_default   FINAL's grade-<h> · grade-4p-<h> · the six's grade-real-<k>
  vector       bare_dated     grade-dated-<h> · grade-4p-<h> · grade-real-<k>   (dated: revision 33)
  vector 30K   bare_dated_b30000  grade-v30k-<h> · grade-v30k-4p-<h> · grade-v30k-<k>   (its own stages, run last)
  long context long_dated     grade-dated-<h> · grade-4p-<h> · grade-real-<k>
  Mem0/A-Mem/Graphiti         grade-z4-<s>-<h> · grade-z44p-<s>-<h> · grade-z4-<s>-<k>
FINAL's undated baselines, ICE at 2,000 tokens and recent turns only are not in the union (revision 38).

The change over time is its own table, from the four points only (points-map.json: the ask that is each family's
observation at each point): (a) ACC at each point over every family introduced by then; (b) the same families followed —
those introduced by the 25% point, and by the 50% point — at every later point; (c) right answers kept, lost and
regained from one point to the next; (d) prompt tokens at each point beside the history's own length there; (e) ACC at
each point by question type, shown where a point has at least MIN_CELL families.

    union.py            writes experiments/final/results/UNION.{json,md}; a system or history not graded yet is left out and listed
"""
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

FINAL, Z4 = ROOT / "logs/final-run-main", ROOT / "logs/z4-run-main"
FP = ROOT / "logs/final-fourpoint"
OUT = ROOT / "experiments/final/results"
PRIVATE = ("A", "SW", "LAP", "ICE2", "B")
SYNTHETIC = ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9")          # S8 beside S1, outside the totals (as in FINAL)
REAL = ("STORY", "NOVEL", "VIDEO", "CIRCUIT", "STUDENT", "DEMAND")
SUITES = {"private": PRIVATE, "synthetic": SYNTHETIC, "six people": REAL, "S8 (S1's style twin)": ("S8",)}
SYSTEMS = ("ICE", "vector", "vector 30K", "long context", "Mem0", "A-Mem", "Graphiti")
OWN = {"full_default": "ICE", "bare_dated": "vector", "bare_dated_b30000": "vector 30K", "long_dated": "long context",
       "mem0": "Mem0", "amem": "A-Mem", "graphiti": "Graphiti"}
SHARES = ("25", "50", "75", "100")
ID = re.compile(r"^(.*)@(\d+)#(\d+)$")
RESAMPLES, SEED, MIN_CELL = 2000, 20261204, 10


def per_question(folder):
    p = Path(folder) / "report.json"
    return ((json.loads(p.read_text()) if p.exists() else {}).get("scoring") or {}).get("per_question") or {}


def sources(h):
    """(folder, the conditions taken from it) for one history."""
    out = []
    if h in REAL:
        out += [(FINAL / f"grade-real-{h}", ("full_default", "bare_dated", "long_dated")),
                (FINAL / f"grade-v30k-{h}", ("bare_dated_b30000",))]
    else:
        out += [(FINAL / f"grade-{h}", ("full_default",)), (FINAL / f"grade-dated-{h}", ("bare_dated", "long_dated")),
                (FINAL / f"grade-v30k-{h}", ("bare_dated_b30000",)),
                (FINAL / f"grade-4p-{h}", ("full_default", "bare_dated", "long_dated")),
                (FINAL / f"grade-v30k-4p-{h}", ("bare_dated_b30000",))]
    for s in ("mem0", "amem", "graphiti"):
        out.append((Z4 / f"grade-z4-{s}-{h}", (s,)))
        if h not in REAL:
            out.append((Z4 / f"grade-z44p-{s}-{h}", (s,)))
    return out


def observations(histories):
    """{(system, "h|ask"): outcome}, {"h|ask": question facts}, [folders not graded yet]."""
    obs, facts, missing = {}, {}, []
    for h in histories:
        for folder, conds in sources(h):
            pq = per_question(folder)
            if not pq:
                missing.append(str(folder.relative_to(ROOT)))
            for ask, q in pq.items():
                key = f"{h}|{ask}"
                facts.setdefault(key, {k: v for k, v in q.items() if k != "outcomes"})
                for c in conds:
                    o = q["outcomes"].get(c)
                    if o and o.get("m1") is not None:
                        obs[(OWN[c], key)] = o
    return obs, facts, missing


def family(key):
    m = ID.match(key.split("|", 1)[1])
    return f"{key.split('|')[0]}|{m.group(1)}" if m else key


def boot(per_family, stat):
    fams = list(per_family.values())
    if len(fams) < 2:
        return None
    rng = random.Random(SEED)
    vals = sorted(v for v in (stat(rng.choices(fams, k=len(fams))) for _ in range(RESAMPLES)) if v is not None)
    return [round(vals[int(0.025 * len(vals))], 4), round(vals[int(0.975 * len(vals)) - 1], 4)] if vals else None


def suite_table(obs, keys):
    rows = {}
    for s in SYSTEMS:
        mine = [k for k in keys if (s, k) in obs]
        if not mine:
            continue
        fams = defaultdict(list)
        for k in mine:
            fams[family(k)].append(obs[(s, k)])
        mean = lambda groups, m: (sum(o[m] for g in groups for o in g) / sum(len(g) for g in groups)) if groups else None
        rows[s] = dict(observations=len(mine), families=len(fams), acc=round(mean(list(fams.values()), "m1"), 4),
                       acc_ci95=boot(fams, lambda g: mean(g, "m1")), sca=round(mean(list(fams.values()), "m2"), 4),
                       prompt_tokens=round(sum(obs[(s, k)].get("prompt_tokens") or 0 for k in mine) / len(mine)))
        if s != "ICE":
            pairs = defaultdict(list)
            for k in mine:
                if ("ICE", k) in obs:
                    pairs[family(k)].append((obs[("ICE", k)]["m1"], obs[(s, k)]["m1"]))
            if pairs:
                diff = lambda g: sum(a - b for p in g for a, b in p) / sum(len(p) for p in g)
                rows[s]["ice_minus"] = dict(pairs=sum(len(v) for v in pairs.values()), diff=round(diff(list(pairs.values())), 4),
                                            ci95=boot(pairs, diff))
    return rows


def four_point_table(obs, histories):
    """Over the four points only: (a) ACC per point, (b) the cohorts followed, (c) kept/lost/regained, (d) tokens, (e) types."""
    out = {}
    for s in SYSTEMS:
        at = defaultdict(dict)                       # share -> {family: outcome}
        types, tokens, hist_tokens = {}, defaultdict(list), defaultdict(list)
        for h in histories:
            pm = FP / h / "points-map.json"
            if not pm.exists():
                continue
            for share, fam_ask in json.loads(pm.read_text()).items():
                for fam, ask in fam_ask.items():
                    o = obs.get((s, f"{h}|{ask}"))
                    if o:
                        at[share][f"{h}|{fam}"] = o
                        tokens[share].append(o.get("prompt_tokens") or 0)
            rep = FP / h / "report.json"
            if rep.exists():
                r = json.loads(rep.read_text())
                for share, cp in r["points"].items():
                    hist_tokens[share].append(cp)
        if not at:
            continue
        acc = lambda d: round(sum(o["m1"] for o in d.values()) / len(d), 4) if d else None
        cohorts = {c: {sh: acc({f: o for f, o in at[sh].items() if f in at[c]}) for sh in SHARES if int(sh) >= int(c)}
                   for c in ("25", "50")}
        moves = {}
        for a, b in zip(SHARES, SHARES[1:]):
            both = set(at[a]) & set(at[b])
            moves[f"{a}->{b}"] = dict(families=len(both),
                                      kept=sum(at[a][f]["m1"] and at[b][f]["m1"] for f in both),
                                      lost=sum(at[a][f]["m1"] and not at[b][f]["m1"] for f in both),
                                      regained=sum(not at[a][f]["m1"] and at[b][f]["m1"] for f in both))
        by_type = defaultdict(dict)
        for sh in SHARES:
            groups = defaultdict(list)
            for f, o in at[sh].items():
                groups[o.get("type") or "?"].append(o["m1"])
            for t, v in groups.items():
                if len(v) >= MIN_CELL:
                    by_type[t][sh] = dict(n=len(v), acc=round(sum(v) / len(v), 4))
        out[s] = dict(acc={sh: dict(families=len(at[sh]), acc=acc(at[sh])) for sh in SHARES}, cohorts=cohorts,
                      moves=moves, prompt_tokens={sh: round(sum(v) / len(v)) if v else None for sh, v in tokens.items()},
                      by_type=dict(by_type))
    return out


def main():
    result, md, missing = {}, ["# Full LSREP — every observation counted (revision 38)", ""], []
    for suite, hs in SUITES.items():
        obs, facts, miss = observations(hs)
        missing += miss
        for key in facts:                            # the outcome's type travels with each observation
            for s in SYSTEMS:
                if (s, key) in obs:
                    obs[(s, key)] = dict(obs[(s, key)], type=facts[key].get("type"))
        result[suite] = dict(table=suite_table(obs, list(facts)), four_points=four_point_table(obs, hs))
        md += [f"## {suite}", "", "| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |",
               "|---|---|---|---|---|---|---|---|"]
        for s, r in result[suite]["table"].items():
            ci = r["acc_ci95"]
            d = r.get("ice_minus")
            interval = "—" if not ci else f"{100 * ci[0]:.1f} … {100 * ci[1]:.1f}"
            versus = "—" if not d else f"{100 * d['diff']:+.1f} ({d['pairs']} pairs)"
            md.append(f"| {s} | {r['observations']} | {r['families']} | {100 * r['acc']:.1f} | {interval} | "
                      f"{100 * r['sca']:.1f} | {r['prompt_tokens']} | {versus} |")
        md.append("")
    result["not_graded_yet"] = sorted(set(missing))
    md += ["Not graded yet (left out above):", ""] + [f"- {m}" for m in result["not_graded_yet"]]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "UNION.json").write_text(json.dumps(result, indent=1) + "\n")
    (OUT / "UNION.md").write_text("\n".join(md) + "\n")
    print(json.dumps({k: {s: (v["observations"], v["acc"]) for s, v in r["table"].items()} for k, r in result.items()
                      if k != "not_graded_yet"}))


if __name__ == "__main__":
    main()
