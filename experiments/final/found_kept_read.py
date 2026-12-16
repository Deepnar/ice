"""Where each memory system loses an answer, on the same questions for all six: was the text found, was the answer right once it was found, and when a
replaced value was given, was the update in the prompt? (2026-12-16; from saved prompts and grades, no model call.)

Added 2026-12-17: *pairs*, two systems on the questions where BOTH found everything, since "right once all found" otherwise compares different questions;
the share of each system's wrong answers that had everything; and *old_rate*, how often an old value is given when both values' turns are in the prompt
against when they are not, which a count of old answers alone cannot say.

The questions are those every system was graded on, so no system has an easier set: the original questions of the 13 older histories. "Found" counts the
turns the key cites for the value that holds now (why_wrong.needed). A piece made from a turn counts as having found it whether or not it kept the words.

    uv run --no-sync python experiments/final/found_kept_read.py      writes experiments/final/results/FOUND_KEPT_READ.json
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import union as U  # noqa: E402
from experiments.final import why_wrong as W  # noqa: E402

SYSTEMS = (*W.SEARCH, "long context")


def rate(rows):
    """[(family, 0 or 1)] -> n, share, the families' interval."""
    fams = defaultdict(list)
    for f, x in rows:
        fams[f].append(x)
    avg = lambda g: sum(map(sum, g)) / sum(map(len, g))
    return dict(n=len(rows), share=round(avg(list(fams.values())), 4), ci95=U.boot(fams, avg)) if rows else dict(n=0)


def pairs(obs, here, cited):
    """{"A vs B": both systems' accuracy and the paired difference on the questions where each had every needed turn}."""
    out = {}
    for a, b in (("A-Mem", "ICE"), ("Mem0", "ICE"), ("Graphiti", "ICE"), ("vector", "ICE"), ("Mem0", "A-Mem"), ("Graphiti", "A-Mem")):
        keys, fams = [k for k in cited if here[(a, k)] == here[(b, k)] == 1], defaultdict(list)
        for k in keys:
            fams[U.family(k)].append(int(obs[(a, k)]["m1"]) - int(obs[(b, k)]["m1"]))
        out[f"{a} vs {b}"] = dict(n=len(keys), first=rate([(U.family(k), int(obs[(a, k)]["m1"])) for k in keys]).get("share"),
                                  second=rate([(U.family(k), int(obs[(b, k)]["m1"])) for k in keys]).get("share"),
                                  diff=round(sum(map(sum, fams.values())) / len(keys), 4),
                                  ci95=U.boot(fams, lambda g: sum(map(sum, g)) / sum(map(len, g))))
    return out


def old_rate(hs):
    """Per raw-text system and for the three together: the rate of old values with both layers shown, without, and the difference."""
    obs, facts, _ = U.observations(hs)
    rows = W.layer_rows(hs, obs, facts)
    out = {}
    for name, systems in (("ICE", ("ICE",)), ("vector", ("vector",)), ("long context", ("long context",)), ("three", ("ICE", "vector", "long context"))):
        fams = defaultdict(list)
        for s in systems:
            for k, cell, old in rows.get(s, ()):
                fams[U.family(k)].append((cell == "both", int(old)))
        share = lambda g, both: (lambda x: sum(x) / len(x) if x else None)([o for f in g for b, o in f if b is both])
        gap = lambda g: None if None in (share(g, True), share(g, False)) else share(g, True) - share(g, False)
        groups = list(fams.values())
        count = lambda both: [sum(o for f in groups for b, o in f if b is both), sum(b is both for f in groups for b, _ in f)]
        out[name] = dict(both=count(True), otherwise=count(False), both_share=round(share(groups, True), 4), otherwise_share=round(share(groups, False), 4),
                         diff=round(gap(groups), 4), ci95=U.boot(fams, gap))
    return out


def analyse(hs):
    obs, facts, _ = U.observations(hs)
    here, _ = W.arrived(hs)
    common = {k for k in facts if all((s, k) in obs for s in SYSTEMS)}
    cited = [k for k in sorted(common) if all((s, k) in here for s in SYSTEMS)]
    lay = W.layers(hs, obs, facts, common)
    out = dict(questions=len(common), with_evidence=len(cited))
    for s in SYSTEMS:
        right = lambda keep, s=s: rate([(U.family(k), int(obs[(s, k)]["m1"])) for k in cited if keep(here[(s, k)])])
        cells = {c: v for c, v in lay[s].items() if c != "given"}
        out[s] = dict(found=round(sum(here[(s, k)] for k in cited) / len(cited), 4), all_found=round(sum(here[(s, k)] == 1 for k in cited) / len(cited), 4),
                      wrong=sum(not obs[(s, k)]["m1"] for k in cited), wrong_all_found=sum(not obs[(s, k)]["m1"] for k in cited if here[(s, k)] == 1),
                      right_all_found=right(lambda x: x == 1), right_none_found=right(lambda x: x == 0), right=rate([(U.family(k), int(obs[(s, k)]["m1"])) for k in cited]),
                      changed=sum(v["asks"] for v in cells.values()), old_given=sum(v["old_given"] for v in cells.values()),
                      **{f"old_given_{c.replace(' ', '_')}": cells.get(c, {}).get("old_given", 0) for c in ("both", "new only", "old only", "neither")})
    out["pairs"] = pairs(obs, here, cited)
    return out


def main():
    res = {n: analyse(hs) for n, hs in (("private", U.PRIVATE), ("synthetic", U.SYNTHETIC))}
    old = {n: old_rate(hs) for n, hs in (("real", (*U.REAL, *U.PRIVATE)), ("six people", U.REAL), ("synthetic", U.SYNTHETIC))}
    (U.OUT / "FOUND_KEPT_READ.json").write_text(json.dumps(dict(res, old_rate=old), indent=1) + "\n")
    for n, by in res.items():
        print(n, by["questions"], by["with_evidence"])
        for s in SYSTEMS:
            print("  ", s, {k: v for k, v in by[s].items()})
        for name, v in by["pairs"].items():
            print("  ", name, v)
    for n, by in old.items():
        for s, v in by.items():
            print(n, s, v)


if __name__ == "__main__":
    main()
