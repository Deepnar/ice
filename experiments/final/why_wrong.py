"""Why an answer is wrong: was the text it needed in the prompt, or was it there and not used? From saved prompts and grades (2026-12-16; no model call).

needed    the turns the key cites for the value that holds now. Retrieving systems: the turns their selection came from. Long context: the turns
          inside its window (`window` of the question, so only all or not all).
wrong     every wrong answer: the needed text all there / part / none.
old       an old value given as current, after a change (wrong-month keys left out): was the new value's turn in the prompt?
lost      right at one point, wrong at the next, the key the same at both: what share of the needed text was there at each?
layers    asks after a change whose replaced value has its own turns (the key valid at an earlier ask of the same question, or the turns a synthetic
          key marks as no longer current): was the old text in the prompt, the new, or both, and how often was the old value then given?
Exploratory. A cited turn can be present with other turns contradicting it, and a key cites one place where a fact may be said in several, so "not there"
is an upper bound on what retrieval is to blame for.

    uv run --no-sync python experiments/final/why_wrong.py      writes experiments/final/results/WHY_WRONG.{json,md}
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import breakdowns as B  # noqa: E402
from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.key_dates import wrong_month_keys  # noqa: E402

SEARCH = ("ICE", "vector", "Mem0", "A-Mem", "Graphiti")


def needed(o):
    cites = [c for c in (o.get("reference") or {}).get("citations") or [] if c.get("turn") is not None]
    now = [c for c in cites if c.get("current")] if any("current" in c for c in cites) else cites
    return {int(c["turn"]) for c in now or cites}


def arrived(hs):
    """{(system, "h|ask"): share of the needed turns in the prompt}, {"h|ask": key text}."""
    out, key = {}, {}
    for h in hs:
        occ, places = E.keys(h), E.selections(h)
        asks = {a for folder, conds in U.sources(h) if "full_default" in conds for a in U.per_question(folder)}
        for ask in asks:
            o, k = occ[ask], f"{h}|{ask}"
            key[k] = json.dumps([(o.get("reference") or {}).get(x) for x in ("required", "superseded")], sort_keys=True)
            want = needed(o)
            if not want or o.get("expected_abstention"):
                continue
            for s in SEARCH:
                p = next((p for u, c in places[s] if (p := R.ranking(u, c, ask)) is not None), None)
                if p is not None:
                    out[(s, k)] = len(set().union(*p) & want) / len(want) if p else 0.0
    return out, key


def replaced(hs):
    """{"h|ask": turns that held the value the question had before it changed}, never a turn the current key cites."""
    out = {}
    for h in hs:
        by = defaultdict(list)
        for ask, o in E.keys(h).items():
            by[U.family(f"{h}|{ask}")].append((int(o["checkpoint_turn"]), ask, o))
        for asks in by.values():
            for turn, ask, o in asks:
                now, ref = needed(o), o.get("reference") or {}
                cites = [c for c in ref.get("citations") or [] if c.get("turn") is not None]
                old = {int(c["turn"]) for c in cites if c.get("current") is False}
                for t, _, e in asks:
                    r = e.get("reference") or {}
                    if t < turn and r.get("required") != ref.get("required") and set(map(str, r.get("required") or [])) & set(map(str, ref.get("superseded") or [])):
                        old |= needed(e)
                if old - now:
                    out[f"{h}|{ask}"] = old - now
    return out


def layers(hs, obs, facts):
    wrong_keys, old, out = wrong_month_keys(), replaced(hs), {}
    asks = [k for k in facts if facts[k].get("updated") and k in old and k not in wrong_keys]
    occ, places = {h: E.keys(h) for h in hs}, {h: E.selections(h) for h in hs}
    for s in SEARCH[:2]:
        cells = defaultdict(lambda: [0, 0])
        for k in asks:
            h, ask = k.split("|", 1)
            p = next((p for u, c in places[h][s] if (p := R.ranking(u, c, ask)) is not None), None)
            o = obs.get((s, k))
            if p is None or o is None:
                continue
            got, new = set().union(*p) if p else set(), needed(occ[h][ask])
            cell = ("both" if got & old[k] else "new only") if got & new else ("old only" if got & old[k] else "neither")
            cells[cell][0] += 1
            cells[cell][1] += bool(o["outdated"]) and not o["m1"]
        out[s] = {c: dict(asks=n, old_given=x) for c, (n, x) in cells.items()}
    return out


def bucket(x):
    return "all" if x == 1 else "none" if x == 0 else "part"


def analyse(hs):
    obs, facts, _ = U.observations(hs)
    here, key = arrived(hs)
    for k, f in facts.items():                                                # long context holds the text unless it lies beyond the window
        if f.get("window") in ("in", "out"):
            here[("long context", k)] = 1.0 if f["window"] == "in" else 0.0
    wrong_keys, at, out = wrong_month_keys(), B.points(hs), {}
    for s in (*U.LED, "Mem0", "A-Mem", "Graphiti"):
        mine = {k: o for (n, k), o in obs.items() if n == s}
        if not mine:
            continue
        wrong, old, lost, kept = Counter(), Counter(), Counter(), Counter()
        before = after = 0.0
        for k, o in mine.items():
            if (s, k) in here and not o["m1"]:
                wrong[bucket(here[(s, k)])] += 1
            if facts[k].get("updated") and k not in wrong_keys and (s, k) in here:
                old["asks"] += 1
                if o["outdated"] and not o["m1"]:
                    old["old", bucket(here[(s, k)])] += 1
        for a, b in zip(U.SHARES, U.SHARES[1:]):
            for f in set(at[a]) & set(at[b]):
                x, y = at[a][f], at[b][f]
                if x in mine and y in mine and mine[x]["m1"] and key[x] == key[y] and (s, x) in here and (s, y) in here:
                    if mine[y]["m1"]:
                        kept[bucket(here[(s, y)])] += 1
                    else:
                        lost[("fell" if here[(s, y)] < here[(s, x)] else "same or more"), bucket(here[(s, y)])] += 1
                        before, after = before + here[(s, x)], after + here[(s, y)]
        n = sum(lost.values())
        out[s] = dict(wrong=dict(wrong, n=sum(wrong.values())),
                      old=dict(asks=old["asks"], n=sum(v for k, v in old.items() if k != "asks"), **{b: old["old", b] for b in ("all", "part", "none")}),
                      lost=dict(n=n, text_fell=sum(v for (w, _), v in lost.items() if w == "fell"), text_there=sum(v for (_, b), v in lost.items() if b == "all"),
                                before=round(before / n, 4) if n else None, after=round(after / n, 4) if n else None, kept=sum(kept.values())))
    out["layers"] = layers(hs, obs, facts)
    return out


def markdown(res):
    out = ["# Why answers are wrong", "", "Written by `experiments/final/why_wrong.py`; do not edit by hand. Was the turn holding the right value in the prompt?", ""]
    for name, by in res.items():
        out += [f"## {name}", "", "| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |",
                "|" + "---|" * 12]
        for s, r in by.items():
            if s == "layers":
                continue
            w, o, x = r["wrong"], r["old"], r["lost"]
            out.append(f"| {s} | {w['n']} | {w.get('all', 0)} | {w.get('part', 0)} | {w.get('none', 0)} | {o['n']} of {o['asks']} | {o['all']} | {o['part'] + o['none']} | {x['n']} | {x['text_fell']} | {x['text_there']} | "
                       + (f"{100 * x['before']:.1f}, {100 * x['after']:.1f}" if x["n"] else "—") + " |")
        out += ["", "Which layer was on the page, after a change (asks; old value given):", ""]
        out += [f"- {s}: " + "; ".join(f"{c} {v['asks']}, {v['old_given']}" for c, v in sorted(cells.items())) for s, cells in by["layers"].items()] + [""]
    return "\n".join(out) + "\n"


def main():
    res = {n: analyse(hs) for n, hs in (("real people", U.REAL + U.PRIVATE), ("six people", U.REAL), ("private", U.PRIVATE), ("synthetic", U.SYNTHETIC))}
    (U.OUT / "WHY_WRONG.json").write_text(json.dumps(res, indent=1) + "\n")
    (U.OUT / "WHY_WRONG.md").write_text(markdown(res))
    print(markdown(res))


if __name__ == "__main__":
    main()
