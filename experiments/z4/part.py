"""Z4's stages by part — revision 15 of FINAL puts Z4's cloud work third (after FINAL's main results and
its special cases), while its local part may run beside FINAL's LongMemEval once BEAM 500K is done.

    local   the model tag, A-Mem's pinned layer, every system's ingest + search and wrap (GPU, local)
    cloud   every system's answers and grades (the plan's allowance — tier 3)

Prints the part's stage keys, comma-separated, in run order, for
`run_z4.py run --name main --only "$(... part.py --part local)"` (add `--limit N` to both for a slice).
Read-only: it starts nothing.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.z4 import run_z4 as R  # noqa: E402

PARTS = ("local", "cloud")


def part_of(key):
    return "cloud" if key.startswith(("cloud-", "grade-")) else "local"


def keys(part, limit=None):
    return [s.key for s in R.z4_stages(limit) if part_of(s.key) == part]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--part", choices=PARTS, required=True)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    print(",".join(keys(args.part, args.limit)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
