"""Revisions 41 to 43, read-out: does ICE's lead over vector search hold when another model answers? Qwen3.6 35B-A3B (this machine) and
Muse Spark 1.2, the same small OpenAI judge for both; on all questions and without those about time, because vector search has no dates
here (Muse's on the six people has). Also Muse's answers under two judges: its own family's (Muse Spark 1.3,
the registered run) and this run's. No model call.

    uv run --no-sync python experiments/final/second_model.py      # any time: a model's suite shows once ALL its grades are in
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
MODELS = ("qwen", "muse")
CELLS = ("qwen-ice", "qwen-vector", "muse-ice", "muse-vector")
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


def about_time(history):
    """The ask ids of the questions about time (the key's own type), from the file the grader read."""
    path = (ROOT / f"experiments/synth/plans/{history}.final-occurrences.json" if history in SUITES["syn"] else
            ROOT / f"logs/final-fourpoint/{history}/occurrences-union.json" if history in SUITES["six"] else
            ROOT / f"logs/{'z2-questions-final' if history == 'B' else 'final-questions'}/{history}/occurrences.json")
    return {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}" for o in json.loads(path.read_text()) if o["type"] == "temporal"}


def questions(histories, cells, load=graded, time=None):
    """[(family, {cell: right?})] over the questions every one of *cells* has a grade for; None if a history is not finished.
    *time*: history -> the ask ids to leave out."""
    out = []
    for h in histories:
        got = {c: load(c, h) for c in cells}
        if any(v is None for v in got.values()):
            return None
        for ask in sorted(set.intersection(*(set(v) for v in got.values())) - (time(h) if time else set())):
            out.append(((h, ask.split("@")[0]), {c: got[c][ask] for c in cells}))
    return out


def measure(rows, seed=1, draws=DRAWS):
    """Accuracy of each cell, ICE minus vector under each answering model, and (with both) how far that moves; whole families resampled."""
    cells = tuple(rows[0][1])
    families = {}
    for fam, right in rows:
        s = families.setdefault(fam, [0] * (len(cells) + 1))
        for i, c in enumerate(cells):
            s[i] += right[c]
        s[-1] += 1

    def stats(groups):
        t = [sum(x) for x in zip(*groups)]
        acc = {c: 100 * x / t[-1] for c, x in zip(cells, t)}
        gaps = {f"{m}_gap": acc[f"{m}-ice"] - acc[f"{m}-vector"] for m in MODELS if f"{m}-ice" in acc}
        return gaps if len(gaps) == 1 else dict(gaps, change=gaps["qwen_gap"] - gaps["muse_gap"])
    groups, rng = list(families.values()), random.Random(seed)
    boots = [stats(rng.choices(groups, k=len(groups))) for _ in range(draws)]
    ci = lambda k: [round(sorted(b[k] for b in boots)[int(q * draws)], 1) for q in (0.025, 0.975)]
    return dict(questions=len(rows), families=len(groups), acc={c: round(100 * sum(r[c] for _, r in rows) / len(rows), 1) for c in cells},
                **{k: dict(points=round(v, 1), ci95=ci(k)) for k, v in stats(groups).items()})


def own_judge(cell, history):
    """{ask id: right?} of Muse's answers as Muse's own judge graded them in the registered runs. On the six people vector search has dates."""
    six = history in SUITES["six"]
    cond = {"muse-ice": "full_default", "muse-vector": "bare_dated" if six else "bare_vector"}[cell]
    try:
        rows = json.loads((RUN / f"grade-{'real-' if six else ''}{history}" / "grades.json").read_text())["graded"]
    except OSError:
        return None
    return {k.split("|", 1)[1]: v["grade"] == "correct" for k, v in rows.items() if k.startswith(cond + "|") and v.get("status") == "graded"}


def two_judges(histories, seed=1, draws=DRAWS):
    """The same Muse answers graded by Muse's own judge and by the run's judge: agreement, ICE minus vector under each, and the change."""
    rows = []
    for h in histories:
        got = {(c, j): (graded if j == "run" else own_judge)(c, h) for c in ("muse-ice", "muse-vector") for j in ("run", "own")}
        if any(v is None for v in got.values()):
            return None
        for ask in sorted(set.intersection(*(set(v) for v in got.values()))):
            rows.append(((h, ask.split("@")[0]), {f"{c}|{j}": got[c, j][ask] for c, j in got}))
    keys = tuple(rows[0][1])
    families = {}
    for fam, right in rows:
        families.setdefault(fam, []).append(right)

    def gaps(groups):
        flat = [r for g in groups for r in g]
        acc = {k: 100 * sum(r[k] for r in flat) / len(flat) for k in keys}
        own, run = acc["muse-ice|own"] - acc["muse-vector|own"], acc["muse-ice|run"] - acc["muse-vector|run"]
        return dict(own_gap=own, run_gap=run, change=run - own)
    groups, rng = list(families.values()), random.Random(seed)
    boots = [gaps(rng.choices(groups, k=len(groups))) for _ in range(draws)]
    ci = lambda k: [round(sorted(b[k] for b in boots)[int(q * draws)], 1) for q in (0.025, 0.975)]
    agree = {c: round(100 * sum(r[f"{c}|own"] == r[f"{c}|run"] for _, r in rows) / len(rows), 1) for c in ("muse-ice", "muse-vector")}
    return dict(questions=len(rows), families=len(groups), agreement=agree,
                acc={k: round(100 * sum(r[k] for _, r in rows) / len(rows), 1) for k in keys},
                **{k: dict(points=round(v, 1), ci95=ci(k)) for k, v in gaps(groups).items()})


def main():
    judge = json.loads((RESULTS / "MINI_JUDGE.json").read_text())["chosen"]
    res, lines = {}, [f"# ICE against vector search, two answering models (judge for all: {judge})", "",
                      "ACC (%); differences in points with a 95% interval over families. Vector search has no dates, except Muse's on the six people.", ""]
    gap = lambda g: f"{g['points']:+.1f} [{g['ci95'][0]:+.1f}, {g['ci95'][1]:+.1f}]"
    for title, models in (("Qwen3.6 alone", ("qwen",)), ("Both models, the same questions", MODELS)):
        cells = tuple(c for c in CELLS if c.split("-")[0] in models)
        lines += [f"## {title}", "", "| histories | questions | " + " | ".join(f"{m}: ICE | {m}: vector | difference" for m in models) + (" | change |" if len(models) > 1 else " |"),
                  "|---" * (2 + 3 * len(models) + (len(models) > 1)) + "|"]
        for tag, hs in (*SUITES.items(), ("real", SUITES["priv"] + SUITES["six"])):
            for label, time in (("", None), (", without questions about time", about_time)):
                rows = questions(hs, cells, time=time)
                r = measure(rows) if rows else None
                res.setdefault("+".join(models), {})[tag + ("-notime" if time else "")] = r or dict(finished=False)
                if r:
                    lines.append(f"| {NAMES[tag]}{label} | {r['questions']} | " + " | ".join(
                        f"{r['acc'][m + '-ice']} | {r['acc'][m + '-vector']} | {gap(r[m + '_gap'])}" for m in models) + (f" | {gap(r['change'])} |" if "change" in r else " |"))
                elif not time:
                    lines.append(f"| {NAMES[tag]} | not finished |" + " |" * (3 * len(models) + (len(models) > 1)))
        lines.append("")
    lines += ["## Muse's answers, two judges (Muse's own judge in the registered run, and this run's)", "",
              "| histories | questions | agree on ICE's | agree on vector's | own judge: ICE | vector | difference | this judge: ICE | vector | difference | change |",
              "|---" * 11 + "|"]
    judges = {}
    for tag in ("syn", "priv", "six"):
        r = two_judges(SUITES[tag])
        judges[tag] = r or dict(finished=False)
        if r:
            a = r["acc"]
            lines.append(f"| {NAMES[tag]} | {r['questions']} | {r['agreement']['muse-ice']} | {r['agreement']['muse-vector']} | "
                         f"{a['muse-ice|own']} | {a['muse-vector|own']} | {gap(r['own_gap'])} | {a['muse-ice|run']} | {a['muse-vector|run']} | "
                         f"{gap(r['run_gap'])} | {gap(r['change'])} |")
    lines.append("")
    (RESULTS / "SECOND_MODEL.json").write_text(json.dumps(dict(judge=judge, results=res, two_judges=judges), indent=1) + "\n")
    (RESULTS / "SECOND_MODEL.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
