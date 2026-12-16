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

Beside the suite tables (added 2026-12-15, with the six people's grades): ICE minus vector and long context with the
families' interval and a sign-flip p over families — per suite, per history, per question type, and by whether the
evidence lies inside or beyond the 256K window (by the turns long context's saved prompt holds, long_window.py), the last also over all 19 histories. ACC = right; SCA = right, current
and nothing invented (the judge's raw claim flags: the mechanical claim rule of ALL_RESULTS D3b is not applied here).

A memory system's four-point grades enter a suite only when every history of the suite has them (2026-12-16: the cloud
work ended with Mem0 graded on the five private histories and on S1 alone of the synthetic ones); the histories left
out this way are listed as graded but not used.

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

from experiments.final.key_dates import wrong_month_keys  # noqa: E402

FINAL, Z4 = ROOT / "logs/final-run-main", ROOT / "logs/z4-run-main"
FP = ROOT / "logs/final-fourpoint"
OUT = ROOT / "experiments/final/results"
LONG_WINDOW = OUT / "LONG_WINDOW.json"                                # long_window.py: what long context's saved prompts really held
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


MEMORY = {"mem0": "Mem0", "amem": "A-Mem", "graphiti": "Graphiti"}


def four_points_done(histories):
    """The systems whose four points are graded on every one of *histories* (ICE and the baselines always are)."""
    return {s for s in SYSTEMS if s not in MEMORY.values()} | {
        name for s, name in MEMORY.items()
        if all(per_question(Z4 / (f"grade-z4-{s}-{h}" if h in REAL else f"grade-z44p-{s}-{h}")) for h in histories)}


def observations(histories):
    """{(system, "h|ask"): outcome}, {"h|ask": question facts}, [folders not graded yet]."""
    obs, facts, missing, whole = {}, {}, [], four_points_done(histories)
    held = json.loads(LONG_WINDOW.read_text())
    for h in histories:
        for folder, conds in sources(h):
            if folder.name.startswith("grade-z44p-") and OWN[conds[0]] not in whole:
                graded = " (graded, not used: the suite is incomplete)" if per_question(folder) else ""
                missing.append(str(folder.relative_to(ROOT)) + graded)
                continue
            pq = per_question(folder)
            if not pq:
                missing.append(str(folder.relative_to(ROOT)))
            for ask, q in pq.items():
                key = f"{h}|{ask}"
                facts.setdefault(key, {**{k: v for k, v in q.items() if k != "outcomes"}, "window": held[key][1] if key in held else q.get("window")})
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


def sign_flip(sums, flips=10_000):
    """Two-sided p: how often families with random signs differ from 0 at least as much as seen."""
    rng, total = random.Random(SEED), abs(sum(sums))
    hits = sum(abs(sum(s if rng.random() < 0.5 else -s for s in sums)) >= total - 1e-9 for _ in range(flips))
    return round((1 + hits) / (flips + 1), 4)


def versus(obs, keys, base, measure="m1"):
    """ICE minus *base* on the observations both answered: {pairs, families, diff, ci95, p}."""
    pairs = defaultdict(list)
    for k in keys:
        if ("ICE", k) in obs and (base, k) in obs:
            pairs[family(k)].append(obs[("ICE", k)][measure] - obs[(base, k)][measure])
    if len(pairs) < 2:
        return None
    diff = lambda g: sum(sum(v) for v in g) / sum(len(v) for v in g)
    return dict(pairs=sum(map(len, pairs.values())), families=len(pairs), diff=round(diff(list(pairs.values())), 4),
                ci95=boot(pairs, diff), p=sign_flip([sum(v) for v in pairs.values()]))


LED = ("ICE", "vector", "long context")


def cut(obs, keys, measure="m1"):
    """One row of a cut: the three systems' scores on *keys*, and ICE against the other two."""
    score = {}
    for s in LED:
        v = [obs[(s, k)][measure] for k in keys if (s, k) in obs]
        score[s] = round(sum(v) / len(v), 4) if v else None
    return dict(observations=len(keys), families=len({family(k) for k in keys}), **score,
                vs_vector=versus(obs, keys, "vector", measure), vs_long=versus(obs, keys, "long context", measure))


def cuts(obs, facts, histories):
    keys = list(facts)
    where = lambda f: [k for k in keys if f(k)]
    out = {"all": cut(obs, keys), "all, strict (SCA)": cut(obs, keys, "m2")}
    for w, name in (("in", "evidence inside 256K"), ("out", "evidence beyond 256K")):
        mine = where(lambda k: facts[k].get("window") == w)
        if mine:
            out[name] = cut(obs, mine)
            out[name + ", strict (SCA)"] = cut(obs, mine, "m2")
    out["changed facts"] = cut(obs, where(lambda k: facts[k].get("updated")))
    out["never said"] = cut(obs, where(lambda k: facts[k].get("never_said")))
    by_history = {h: cut(obs, where(lambda k: k.startswith(h + "|"))) for h in histories}
    by_type = {t: cut(obs, where(lambda k: facts[k].get("type") == t))
               for t in sorted({str(facts[k].get("type")) for k in keys})}
    changed = where(lambda k: facts[k].get("updated"))
    rates = {}
    for s in LED:
        mine, old = [obs[(s, k)] for k in keys if (s, k) in obs], [obs[(s, k)] for k in changed if (s, k) in obs]
        if mine:
            rates[s] = dict(invented=round(sum(bool(o["invented"]) for o in mine) / len(mine), 4),
                            outdated_on_changed=round(sum(bool(o["outdated"]) for o in old) / len(old), 4) if old else None,
                            tokens_per_right=round(sum(o.get("prompt_tokens") or 0 for o in mine) / max(1, sum(o["m1"] for o in mine))))
    return dict(cuts=out, by_history=by_history, by_type=by_type, rates=rates)


def cut_md(rows, first):
    pc = lambda x: "—" if x is None else f"{100 * x:.1f}"
    def d(t):
        return "—" if not t or not t["ci95"] else \
            f"{100 * t['diff']:+.1f} [{100 * t['ci95'][0]:+.1f}, {100 * t['ci95'][1]:+.1f}] p {t['p']:.4f}"
    return [f"| {first} | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |",
            "|---|---|---|---|---|---|---|---|"] + \
        [f"| {n} | {r['observations']} | {r['families']} | {pc(r['ICE'])} | {pc(r['vector'])} | {pc(r['long context'])} | "
         f"{d(r['vs_vector'])} | {d(r['vs_long'])} |" for n, r in rows.items() if r["observations"]] + [""]


def four_point_table(obs, histories):
    """Over the four points only: (a) ACC per point, (b) the cohorts followed, (c) kept/lost/regained, (d) tokens, (e) types."""
    out, whole = {}, four_points_done(histories)
    for s in SYSTEMS:
        if s not in whole:
            continue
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


BINS = ("<32K", "32K-128K", "128K-512K", ">512K")


def by_distance(obs, facts):
    """The three systems' ACC by how far back the evidence lies (scoring.py's bins), for the questions that cite any."""
    seen = {facts[k].get("bin") for k in facts} - {None, "no cited turn"}
    if seen - set(BINS):
        raise SystemExit(f"unknown evidence bins {seen - set(BINS)}")
    return {b: cut(obs, [k for k in facts if facts[k].get("bin") == b]) for b in BINS if b in seen}


def each_history_once(by_history):
    """The mean over histories of each system's ACC there: long histories with many questions do not outweigh short ones."""
    rows = [r for r in by_history.values() if all(r[s] is not None for s in LED)]
    mean = {s: round(sum(r[s] for r in rows) / len(rows), 4) for s in LED}
    ahead = {b: sum(r["ICE"] > r[b] for r in rows) for b in LED[1:]}
    return dict(histories=len(rows), **mean, ice_ahead_in=ahead)


def leave_one_out(obs, facts, histories):
    """ICE minus vector and long context with any one history left out: {base: [smallest, largest gap, lowest lower bound]}."""
    out = {}
    for b in LED[1:]:
        rows = [versus(obs, [k for k in facts if not k.startswith(h + "|")], b) for h in histories]
        out[b] = [min(r["diff"] for r in rows), max(r["diff"] for r in rows), min(r["ci95"][0] for r in rows)]
    return out


def after_change(obs, facts):
    """What each system answers the first time a question is asked after its answer changed: {cut: {system: counts}}.
    Asks about a past month whose key had moved on are left out (key_dates.py: there the old value is the right answer).
    current = right now; old = gives the replaced value as current; neither = wrong some other way. "every question" has the
    systems asked everything; "asked of every system" only the asks the memory systems were graded on too."""
    first, wrong = {}, wrong_month_keys()
    for k in facts:
        if facts[k].get("updated") and k not in wrong:
            turn = int(ID.match(k.split("|", 1)[1]).group(2))
            if family(k) not in first or turn < first[family(k)][0]:
                first[family(k)] = (turn, k)
    keys = [k for _, k in first.values()]
    shared = [k for k in keys if all((s, k) in obs for s in (*LED, *MEMORY.values()))]
    out = {}
    for name, mine, systems in (("every question", [k for k in keys if all((s, k) in obs for s in LED)], LED),
                                ("asked of every system", shared, (*LED, *MEMORY.values()))):
        if mine:
            out[name] = {s: dict(n=len(mine), current=sum(bool(obs[(s, k)]["m1"]) for k in mine),
                                 old=sum(bool(obs[(s, k)]["outdated"]) and not obs[(s, k)]["m1"] for k in mine),
                                 neither=sum(not obs[(s, k)]["outdated"] and not obs[(s, k)]["m1"] for k in mine)) for s in systems}
    return out


def original_asks(histories):
    """FINAL's own asks alone, the dated baselines: {system: {questions, acc, prompt_tokens}} (ICE's are in ALL_RESULTS)."""
    out = {}
    for c in ("bare_dated", "long_dated", "bare_dated_b2000"):
        rows = [o for h in histories for q in per_question(FINAL / f"grade-dated-{h}").values()
                if (o := q["outcomes"].get(c)) and o.get("m1") is not None]
        if rows:
            out[c] = dict(questions=len(rows), acc=round(sum(o["m1"] for o in rows) / len(rows), 4),
                          prompt_tokens=round(sum(o.get("prompt_tokens") or 0 for o in rows) / len(rows)))
    return out


def points_md(table):
    md = ["| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |", "|---|---|---|---|---|"]
    for s, r in table.items():
        md.append(f"| {s} | " + " | ".join(f"{100 * r['acc'][p]['acc']:.1f} ({r['acc'][p]['families']})" if r["acc"][p]["acc"] is not None
                                           else "—" for p in SHARES) + " |")
        first = r["cohorts"]["25"]
        md.append(f"| {s}, only the families introduced by 25% | " + " | ".join(
            "—" if first.get(p) is None else f"{100 * first[p]:.1f}" for p in SHARES) + " |")
    return md + [""]


def main():
    result, md, missing = {}, ["# Full LSREP — every observation counted (revision 38)", "",
                               "Written by `experiments/final/union.py`; do not edit by hand. The combined findings are still to be written (ROADMAP, combined-findings).", ""], []
    everything, every_fact = {}, {}
    for suite, hs in SUITES.items():
        obs, facts, miss = observations(hs)
        missing += miss
        for key in facts:                            # the outcome's type travels with each observation
            for s in SYSTEMS:
                if (s, key) in obs:
                    obs[(s, key)] = dict(obs[(s, key)], type=facts[key].get("type"))
        more = cuts(obs, facts, hs)
        result[suite] = dict(table=suite_table(obs, list(facts)), four_points=four_point_table(obs, hs), **more)
        result[suite]["asked"] = len(facts)               # the table's observations are the graded ones
        result[suite]["beyond_window"] = {h: sum(facts[k].get("window") == "out" for k in facts if k.startswith(h + "|")) for h in hs}
        result[suite]["after_change"] = after_change(obs, facts)
        if len(hs) > 2:
            result[suite]["leave_one_out"] = leave_one_out(obs, facts, hs)
        if hs in (PRIVATE, SYNTHETIC):
            result[suite]["original_asks"] = original_asks(hs)
        if not suite.startswith("S8"):
            everything.update(obs)
            every_fact.update(facts)
        md += [f"## {suite}", "", "| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |",
               "|---|---|---|---|---|---|---|---|"]
        for s, r in result[suite]["table"].items():
            ci = r["acc_ci95"]
            d = r.get("ice_minus")
            interval = "—" if not ci else f"{100 * ci[0]:.1f} … {100 * ci[1]:.1f}"
            versus_ice = "—" if not d else f"{100 * d['diff']:+.1f} ({d['pairs']} pairs)"
            md.append(f"| {s} | {r['observations']} | {r['families']} | {100 * r['acc']:.1f} | {interval} | "
                      f"{100 * r['sca']:.1f} | {r['prompt_tokens']} | {versus_ice} |")
        md.append("")
        md += cut_md(more["cuts"], "questions") + cut_md(more["by_history"], "history") + cut_md(more["by_type"], "question type")
        md += ["| system | answers with something unsupported (raw flags) | outdated value on changed facts | prompt tokens per right answer |",
               "|---|---|---|---|"]
        md += [f"| {s} | {100 * r['invented']:.1f} | " + ("—" if r["outdated_on_changed"] is None else f"{100 * r['outdated_on_changed']:.1f}")
               + f" | {r['tokens_per_right']} |" for s, r in more["rates"].items()]
        md += [""] + points_md(result[suite]["four_points"])
    sets = {"all 19 histories": tuple(h for suite, hs in SUITES.items() if not suite.startswith("S8") for h in hs),
            "real people (six + private)": REAL + PRIVATE,
            "synthetic": SYNTHETIC}
    result["pooled"] = {}
    md += ["## Suites together (S8 left out)", ""]
    led = {k: o for k, o in everything.items() if k[0] in LED}      # the systems asked every question of every suite
    result["cumulative"] = {}
    for name, hs in sets.items():
        mine = {k: f for k, f in every_fact.items() if k.split("|")[0] in hs}
        result["pooled"][name] = cuts(everything, mine, ())["cuts"]
        once = each_history_once({h: r for suite in SUITES for h, r in result[suite]["by_history"].items() if h in hs})
        total = dict(table=suite_table(led, list(mine)), four_points=four_point_table(led, hs), each_history_once=once, by_distance=by_distance(led, mine),
                     after_change=after_change(everything, mine), asked=len(mine))
        result["cumulative"][name] = total
        md += [f"### {name}", "", "| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | each history counted once |",
               "|---|---|---|---|---|---|---|---|"]
        md += [f"| {s} | {r['observations']} | {r['families']} | {100 * r['acc']:.1f} | {100 * r['acc_ci95'][0]:.1f} … {100 * r['acc_ci95'][1]:.1f} | "
               f"{100 * r['sca']:.1f} | {r['prompt_tokens']} | {100 * once[s]:.1f} |" for s, r in total["table"].items()]
        md += ["", f"ICE is ahead of vector in {once['ice_ahead_in']['vector']} of {once['histories']} histories and of long context in "
               f"{once['ice_ahead_in']['long context']}.", ""] + points_md(total["four_points"])
        for which, rows in total["after_change"].items():
            md += [f"| first ask after the answer changed, {which} | n | current value | old value | neither |", "|---|---|---|---|---|"]
            md += [f"| {s} | {r['n']} | {r['current']} | {r['old']} | {r['neither']} |" for s, r in rows.items()] + [""]
        md += cut_md(result["pooled"][name], "questions") + cut_md(total["by_distance"], "evidence this many tokens back")
    result["newer_referent"] = {}                        # revision 39: repeated questions checked for a newer thing of the same kind
    for kind, name in (("four points", "referent.json"), ("own repeats", "referent-final.json")):
        done = [json.loads(p.read_text()) for p in sorted(FP.glob(f"*/{name}"))]
        result["newer_referent"][kind] = dict(checked=sum(r["checked"] for r in done), newer=sum(r["yes"] for r in done))
    result["not_graded_yet"] = sorted(set(missing))
    md += ["Not graded yet (left out above):", ""] + [f"- {m}" for m in result["not_graded_yet"]]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "UNION.json").write_text(json.dumps(result, indent=1) + "\n")
    (OUT / "UNION.md").write_text("\n".join(md) + "\n")
    print(json.dumps({k: {s: (v["observations"], v["acc"]) for s, v in r["table"].items()} for k, r in result.items()
                      if k not in ("not_graded_yet", "pooled", "cumulative", "newer_referent")}))


if __name__ == "__main__":
    main()
