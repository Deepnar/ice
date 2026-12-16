"""Revisions 41 and 42, read-out: does ICE's lead over vector search with dates hold when another model answers? Qwen3.6 35B-A3B (this
machine) and Muse Spark 1.2, the same questions, the same small OpenAI judge for both. No model call.

    uv run --no-sync python experiments/final/second_model.py      # any time: a suite shows once ALL its grades are in
writes experiments/final/results/SECOND_MODEL.json and .md (counts and percentages only).
"""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "logs" / "final-run-main"
RESULTS = ROOT / "experiments" / "final" / "results"
SUITES = {"syn": ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"), "priv": ("A", "SW", "LAP", "ICE2", "B"),
          "six": ("STORY", "NOVEL", "VIDEO", "CIRCUIT", "STUDENT", "DEMAND")}
NAMES = {"syn": "Synthetic (8)", "priv": "The author's (5)", "six": "Six people (6)", "real": "Real conversations (11)"}
CELLS = ("qwen-ice", "qwen-vec", "muse-ice", "muse-vec")
DRAWS = 10_000


def graded(cell, history):
    """{ask id: right?} of one system's answers by one model; None while any grade is missing."""
    folder = RUN / f"grade-second-{cell}-{history}"
    try:
        if json.loads((folder / "status.json").read_text()).get("finished") is not True:
            return None
        rows = json.loads((folder / "grades.json").read_text())["graded"]
    except OSError:
        return None
    return {k.split("|", 1)[1]: v["grade"] == "correct" for k, v in rows.items() if v.get("status") == "graded"}


def questions(histories, load=graded):
    """[(family, {cell: right?})] over the questions all four cells have a grade for; None if a history is not finished."""
    out = []
    for h in histories:
        cells = {c: load(c, h) for c in CELLS}
        if any(v is None for v in cells.values()):
            return None
        for ask in sorted(set.intersection(*(set(v) for v in cells.values()))):
            out.append(((h, ask.split("@")[0]), {c: cells[c][ask] for c in CELLS}))
    return out


def measure(rows, seed=1, draws=DRAWS):
    """Accuracy of each cell, ICE minus vector under each answering model, and how far that moves; whole families resampled."""
    families = {}
    for fam, right in rows:
        s = families.setdefault(fam, [0] * (len(CELLS) + 1))
        for i, c in enumerate(CELLS):
            s[i] += right[c]
        s[-1] += 1

    def stats(groups):
        t = [sum(x) for x in zip(*groups)]
        qi, qv, mi, mv = (100 * x / t[-1] for x in t[:-1])
        return dict(qwen_gap=qi - qv, muse_gap=mi - mv, change=(qi - qv) - (mi - mv))
    groups, rng = list(families.values()), random.Random(seed)
    boots = [stats(rng.choices(groups, k=len(groups))) for _ in range(draws)]
    ci = lambda k: [round(sorted(b[k] for b in boots)[int(q * draws)], 1) for q in (0.025, 0.975)]
    return dict(questions=len(rows), families=len(groups), acc={c: round(100 * sum(r[c] for _, r in rows) / len(rows), 1) for c in CELLS},
                **{k: dict(points=round(v, 1), ci95=ci(k)) for k, v in stats(groups).items()})


def main():
    judge = json.loads((RESULTS / "MINI_JUDGE.json").read_text())["chosen"]
    res = {}
    for tag, hs in (*SUITES.items(), ("real", SUITES["priv"] + SUITES["six"])):
        rows = questions(hs)
        res[tag] = measure(rows) if rows else dict(finished=False)
    (RESULTS / "SECOND_MODEL.json").write_text(json.dumps(dict(judge=judge, suites=res), indent=1) + "\n")
    gap = lambda g: f"{g['points']:+.1f} [{g['ci95'][0]:+.1f}, {g['ci95'][1]:+.1f}]"
    lines = [f"# ICE against vector search with dates, two answering models (judge for all: {judge})", "",
             "ACC (%) on the questions graded in all four cells; differences in points, 95% interval over families.", "",
             "| histories | questions | Qwen: ICE | Qwen: vector | difference | Muse: ICE | Muse: vector | difference | change |", "|---|---|---|---|---|---|---|---|---|"]
    for tag, r in res.items():
        if "acc" not in r:
            lines.append(f"| {NAMES[tag]} | not finished | | | | | | | |")
            continue
        a = r["acc"]
        lines.append(f"| {NAMES[tag]} | {r['questions']} | {a['qwen-ice']} | {a['qwen-vec']} | {gap(r['qwen_gap'])} | {a['muse-ice']} | {a['muse-vec']} "
                     f"| {gap(r['muse_gap'])} | {gap(r['change'])} |")
    (RESULTS / "SECOND_MODEL.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
