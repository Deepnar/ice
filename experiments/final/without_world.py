"""The author's histories without WORLD (B), which was read during development (paper 2 review 1, 2026-12-19). Saved grades only.

ICE minus vector search and minus long context on the author's four other histories, every question at its own budget (union.py's
measure and intervals), and ICE at 2K minus vector at 2K with dates (parts.py's small(), its intervals).

    uv run --no-sync python experiments/final/without_world.py    writes experiments/final/results/WITHOUT_WORLD.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.final import parts as P  # noqa: E402
from experiments.final import union as U  # noqa: E402

KEPT = tuple(h for h in U.PRIVATE if h != "B")


def main():
    obs, facts, _ = U.observations(KEPT)
    keys = sorted(facts)
    mean = lambda s: round(sum(obs[(s, k)]["m1"] for k in keys if (s, k) in obs) / max(1, sum((s, k) in obs for k in keys)), 4)
    res = dict(histories=list(KEPT), questions=len(keys),
               own_budget=dict(ice=mean("ICE"), vector=mean("vector"), long=mean("long context"),
                               vector_gap=U.versus(obs, keys, "vector"), long_gap=U.versus(obs, keys, "long context")))
    U.PRIVATE = KEPT                                       # small() reads the suite's histories from union
    res["two_k"] = P.small()["private"]["ICE 2K minus vector 2K, dates"]
    (U.OUT / "WITHOUT_WORLD.json").write_text(json.dumps(res, indent=1) + "\n")
    g, t = res["own_budget"]["vector_gap"], res["two_k"]
    print(f"{len(keys)} questions; ICE minus vector {100 * g['diff']:+.1f} {g['ci95']}; at 2K {100 * t['diff']:+.1f} {t['ci95']}")


if __name__ == "__main__":
    main()
