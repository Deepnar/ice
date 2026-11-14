"""Answer stages FINAL may run now under pre-registration revision 13: answers only, before grading.

Prints, comma-separated, every `cloud-answers-<history>` stage whose read passes are complete and which is
not finished yet — never a grade, audit, subset or cross-judge stage (those wait for the feedback window),
and never a `-special` stage (revision 15: the long/full-context answers are tier 2; cloud_tier.py).
Read-only: it looks at the run's state and starts nothing.

    uv run --no-sync python experiments/final/run_final.py run --name main --lane cloud \\
        --only "$(uv run --no-sync python experiments/final/ready_answers.py)"

Re-run that command as more reads finish; finished answer stages are skipped.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import run_final as F  # noqa: E402
from experiments.z2 import run_z2 as Z  # noqa: E402


def ready(ctx, stages):
    """Answer stages whose every prerequisite stage is complete and which are not complete themselves."""
    by_key = {s.key: s for s in stages}
    return [s.key for s in stages
            if s.key.startswith("cloud-answers-") and not s.key.endswith("-special")   # revision 15: tier 1 only
            and not s.complete(ctx) and all(by_key[n].complete(ctx) for n in s.needs if n in by_key)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--name", default="main")
    args = parser.parse_args()
    ctx = Z.Context(args.name, directory=ROOT / "logs" / f"final-run-{args.name}")
    keys = ready(ctx, F.final_stages())
    if not keys:
        print("no answer stage is ready", file=sys.stderr)
        return 1
    print(",".join(keys))
    return 0


if __name__ == "__main__":
    sys.exit(main())
