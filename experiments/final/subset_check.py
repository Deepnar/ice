"""The second-model checks read as one result: two answering models (Muse Spark 1.2, GPT-6 Luna) and two judges (Muse Spark 1.3, Claude
Haiku 5.5) on the same questions of S5, S9 and B, for ICE, vector search without dates and long context. No model call; FINAL's saved grades.

    uv run --no-sync python experiments/final/subset_check.py
writes experiments/final/results/SUBSET_CHECK.json (counts only).
"""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "logs/final-run-main"
HISTORIES = ("S5", "S9", "B")
SYSTEMS = {"ice": "full_default", "vector": "bare_vector", "long": "long_context"}
CELLS = {"muse-muse": "grade-{}", "muse-haiku": "crossjudge-{}-main", "luna-muse": "subset-grade-{}", "luna-haiku": "crossjudge-{}-subset"}   # answers-judge
DRAWS = 10_000


def right(folder):
    rows = json.loads((RUN / folder / "grades.json").read_text())["graded"]
    return {k: v["grade"] == "correct" for k, v in rows.items() if v.get("status") == "graded"}


def gap(rows, other, seed=1):
    """ICE minus *other* in points, with a 95% interval over families (a family is one question with its repeats)."""
    families = {}
    for ask, r in rows:
        families.setdefault(ask.split("@")[0], []).append(r["ice"] - r[other])
    groups, rng = [(sum(v), len(v)) for v in families.values()], random.Random(seed)
    boots = sorted(sum(a for a, _ in g) / sum(b for _, b in g) for g in (rng.choices(groups, k=len(groups)) for _ in range(DRAWS)))
    return dict(diff=sum(a for a, _ in groups) / len(rows), ci95=[boots[int(.025 * DRAWS)], boots[int(.975 * DRAWS)]],
                only_ice=sum(r["ice"] and not r[other] for _, r in rows), only_other=sum(r[other] and not r["ice"] for _, r in rows))


def main():
    grades = {c: {k: v for h in HISTORIES for k, v in right(path.format(h)).items()} for c, path in CELLS.items()}
    asks = set.intersection(*({k.split("|", 1)[1] for k in g if k.startswith(cond + "|")} for g in grades.values() for cond in SYSTEMS.values()))
    out = dict(histories=HISTORIES, questions=len(asks), families=len({a.split("@")[0] for a in asks}), cells={})
    for c, g in grades.items():
        rows = [(a, {s: g[f"{cond}|{a}"] for s, cond in SYSTEMS.items()}) for a in sorted(asks)]
        out["cells"][c] = dict({s: sum(r[s] for _, r in rows) for s in SYSTEMS}, ice_vector=gap(rows, "vector"), ice_long=gap(rows, "long"))
    official = json.loads((ROOT / "experiments/final/results/ALL_RESULTS.json").read_text())["part_a"]["final-report"]["cross_family_judge"]
    for cell, part, key in (("muse-muse", "on_muse_answers", "muse_m1"), ("muse-haiku", "on_muse_answers", "other_m1"),
                            ("luna-muse", "on_other_family_answers", "muse_m1"), ("luna-haiku", "on_other_family_answers", "other_m1")):
        mine = sum(out["cells"][cell][s] for s in SYSTEMS) / (3 * len(asks))
        assert abs(mine - official[part][key]) < 1e-3, (cell, mine, official[part][key])      # the same answers FINAL's report counted
    (ROOT / "experiments/final/results/SUBSET_CHECK.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
