"""FINAL's cloud work in the order revision 15 sets — prints one tier's stages that can run now.

    1 main-answers   the main conditions' answers (= ready_answers.py)
    2 main-grades    the audits and the main conditions' grades (after the feedback window)
    3 special        the long/full-context answers, the full-history upper bound, their grades —
                     at the end of FINAL
    (Z4 runs here, on its own runner)
    4 second-model   the cloud-answerer subset and the cross-family judge — last of all

A stage is listed when it is not finished and every stage it needs is finished or listed before it
(the runner counts a need it finished earlier in the same run, so audit-B → grade-B is one run).
Several tiers chain the same way, in revision 15's order: `--tier main-grades special`. The list is
comma-separated, in run order, for
`run_final.py run --name main --lane cloud --only "$(... cloud_tier.py --tier T [T ...])"`.
Re-run it as stages finish. Read-only: it looks at the run's state and starts nothing.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import run_final as F  # noqa: E402
from experiments.z2 import run_z2 as Z  # noqa: E402

TIERS = ("main-answers", "main-grades", "special", "second-model")


def tier_of(key):
    """The revision-15 tier of a cloud stage, or None for a local or preparation stage."""
    if key == "subset" or key.startswith("crossjudge-"):
        return "second-model"
    if key.endswith("-special") or key.startswith("upper-"):
        return "special"
    if key.startswith("cloud-answers-"):
        return "main-answers"
    if key.startswith(("grade-", "audit-")):
        return "main-grades"
    return None


def ready(ctx, stages, tiers):
    """The unfinished stages of *tiers* whose needs are finished or listed earlier (run order)."""
    tiers = (tiers,) if isinstance(tiers, str) else tuple(tiers)
    by_key, listed = {s.key: s for s in stages}, []
    for s in stages:
        if tier_of(s.key) in tiers and not s.complete(ctx) \
                and all(n in listed or by_key[n].complete(ctx) for n in s.needs if n in by_key):
            listed.append(s.key)
    return listed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--name", default="main")
    parser.add_argument("--tier", choices=TIERS, nargs="+", required=True,
                        help="one tier, or several chained in revision 15's order")
    args = parser.parse_args()
    ctx = Z.Context(args.name, directory=ROOT / "logs" / f"final-run-{args.name}")
    keys = ready(ctx, F.final_stages(), args.tier)
    if not keys:
        print(f"no {' / '.join(args.tier)} stage is ready", file=sys.stderr)
        return 1
    print(",".join(keys))
    return 0


if __name__ == "__main__":
    sys.exit(main())
