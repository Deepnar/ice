"""Where each memory system loses an answer, on the same questions for all six: was the text found, was the answer right once it was found, and when a
replaced value was given, was the update in the prompt? (2026-12-16; from saved prompts and grades, no model call.)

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


def analyse(hs):
    obs, facts, _ = U.observations(hs)
    here, _ = W.arrived(hs)
    common = {k for k in facts if all((s, k) in obs for s in SYSTEMS)}
    cited = [k for k in common if all((s, k) in here for s in SYSTEMS)]
    lay = W.layers(hs, obs, facts, common)
    out = dict(questions=len(common), with_evidence=len(cited))
    for s in SYSTEMS:
        right = lambda keep, s=s: rate([(U.family(k), int(obs[(s, k)]["m1"])) for k in cited if keep(here[(s, k)])])
        cells = {c: v for c, v in lay[s].items() if c != "given"}
        out[s] = dict(found=round(sum(here[(s, k)] for k in cited) / len(cited), 4), all_found=round(sum(here[(s, k)] == 1 for k in cited) / len(cited), 4),
                      right_all_found=right(lambda x: x == 1), right_none_found=right(lambda x: x == 0), right=rate([(U.family(k), int(obs[(s, k)]["m1"])) for k in cited]),
                      changed=sum(v["asks"] for v in cells.values()), old_given=sum(v["old_given"] for v in cells.values()),
                      **{f"old_given_{c.replace(' ', '_')}": cells.get(c, {}).get("old_given", 0) for c in ("both", "new only", "old only", "neither")})
    return out


def main():
    res = {n: analyse(hs) for n, hs in (("private", U.PRIVATE), ("synthetic", U.SYNTHETIC))}
    (U.OUT / "FOUND_KEPT_READ.json").write_text(json.dumps(res, indent=1) + "\n")
    for n, by in res.items():
        print(n, by["questions"], by["with_evidence"])
        for s in SYSTEMS:
            print("  ", s, {k: v for k, v in by[s].items()})


if __name__ == "__main__":
    main()
