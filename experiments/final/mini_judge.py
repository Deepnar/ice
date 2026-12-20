"""Revisions 41 and 42: is a small OpenAI model good enough to grade LSREP? Each candidate grades every answer people have graded
(FINAL's blind sample and the six people's), with grade.py's own prompt and inputs, and is set beside the people and beside Muse 1.3.
Round 1: GPT-4o-mini, GPT-4.1-mini. Round 2, after both failed: the newer small models of the same free allowance.

    uv run --no-sync python experiments/final/run_final.py run --name main --only mini-judge-test-2   # the runner's stage
writes logs/final-run-main/mini-judge-test/<role>/<history>/grade-raw.jsonl (durable, resumable) and
experiments/final/results/MINI_JUDGE.json (counts only, no text), where `chosen` is the judge the rule of revision 41 picks.
"""
import json
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import human_sample as H  # noqa: E402
from experiments.z2 import grade as G  # noqa: E402

ROUNDS = {1: ("gpt4omini-json", "gpt41mini-json"), 2: ("gpt54mini", "gpt56luna", "gpt56terra")}
# Round 3 (maintainer, 2026-12-20; docs/DEFERRED_RUNS.md): the cheap OpenRouter candidates, beside gpt56terra (its verdicts are already
# saved: no new call). The author's answers are left out (private text never goes to a new provider without a yes), so round 3 is
# written to its own file and never changes `chosen` above.
ROUNDS[3] = ("or-qwen37flash", "or-hy4flash", "or-qwen4a3b", "or-glm53flash", "gpt56terra")
CHEAP_RESULT = ROOT / "experiments/final/results/MINI_JUDGE_CHEAP.json"
# Round 4 (maintainer 2026-12-20): GLM with less thinking, after GLM's default thinking cost ~3.5x its estimate on the deferred runs.
# The default GLM and gpt56terra reuse their saved round-3 verdicts (no new call), for comparison on the same answers.
ROUNDS[4] = ("or-glm53flash-low", "or-glm53flash", "gpt56terra")   # thinking off: refused by the provider (reasoning mandatory)
GLM_RESULT = ROOT / "experiments/final/results/MINI_JUDGE_GLM.json"
MARGIN = 0.05                                     # at most this far below Muse 1.3's agreement with the people
OUT = H.FINAL / "mini-judge-test"
RESULT = ROOT / "experiments/final/results/MINI_JUDGE.json"
SUITES = {"synthetic": H.SYNTHETIC, "author": tuple(H.PRIVATE), "six": H.SIX}
CORRECT = lambda g: g == "correct"


def sample():
    """[(history, answer key, system, Muse's grade, [the people's grades])] — every answer at least one person graded."""
    load = lambda p: json.loads(p.read_text())
    second = next(p for p in (H.SECOND / "verdicts.json", *sorted(H.SECOND.glob("*verdicts*.json"))) if p.exists())
    rounds = [(load(H.OUT / "key.json"), [load(H.OUT / "verdicts.json"), load(second)]),
              (load(H.SIX_OUT / "key.json"), [H.read_six(H.SIX_OUT / f"grader-{n}-verdicts.json") for n in (1, 2)])]
    rows = []
    for key, people in rounds:
        for i, k in key.items():
            grades = [g for g in ((p.get(i) or {}).get("grade") for p in people) if g in H.GRADES]
            if grades:
                rows.append((k["history"], k["key"], k["condition"], k["judge_grade"], grades))
    return rows


def judge(role, rows):
    """{(history, key): grade} from *role*; synthetic first, then the author's, then the six."""
    from experiments.lme.cloud_provider import load_selected_env
    from experiments.z2 import ledger_merge as M
    from experiments.z2.profiles import generator, metadata
    load_selected_env()
    out, pending = {}, 0
    for h in (h for hs in SUITES.values() for h in hs):
        keys = {k for hh, k, *_ in rows if hh == h}
        if not keys:
            continue
        folder = OUT / role / h
        folder.mkdir(parents=True, exist_ok=True)
        ask = G.judge_caller(M.Calls(folder / "grade-raw.jsonl"), generator(role).generate, metadata(role), h, role=role)
        contexts = [c for k, c in (H.six_contexts(h) if h in H.SIX else H.contexts(h)).items() if k in keys]
        graded, p = G.grade_answers(contexts, folder, ask, dates=G.turn_dates(h))
        pending += p
        out.update({(h, k): v.get("grade") for k, v in graded.items() if v.get("status") == "graded"})
        print(f"{role} {h}: {len(contexts)} answers, {p} pending", flush=True)
    return out, pending


def _saved_only(role):
    """Round 3's report from the verdicts already saved: a judge whose reply was cut is not asked again (it costs and is cut
    the same way); those answers are reported as `unfinished`, the judge's failures, not hidden."""
    from experiments.z2 import profiles

    class _NoCall:
        def generate(self, *a, **k):
            raise RuntimeError(f"{role}: saved verdicts only (ICE_MINI_JUDGE_SAVED_ONLY)")
    globals()["generator"] = lambda r: _NoCall()
    profiles.generator = globals()["generator"]


def agreement(rows, verdicts):
    """Share of human verdicts the judge matches (correct or not), with Muse's on the same ones; answers resampled."""
    rows = [(CORRECT(verdicts[(h, k)]), CORRECT(muse), [CORRECT(g) for g in people]) for h, k, _, muse, people in rows if (h, k) in verdicts]
    if not rows:
        return dict(answers=0)

    def stats(rs):
        n = sum(len(p) for *_, p in rs)
        return (sum(j == x for j, _, p in rs for x in p) / n, sum(m == x for _, m, p in rs for x in p) / n)
    rng = random.Random(0)
    boots = sorted((lambda s: s[0] - s[1])(stats([rng.choice(rows) for _ in rows])) for _ in range(5000))
    mine, muse = stats(rows)
    flat = [(x, j) for j, _, p in rows for x in p]
    return dict(answers=len(rows), verdicts=len(flat), agreement=round(mine, 4), muse_agreement=round(muse, 4), minus_muse=round(mine - muse, 4),
                minus_muse_ci95=[round(boots[125], 4), round(boots[4874], 4)], kappa=round(H.kappa([a for a, _ in flat], [b for _, b in flat]) or 0, 4),
                judge_stricter=sum(x and not j for x, j in flat), judge_looser=sum(j and not x for x, j in flat),
                with_muse=round(sum(j == m for j, m, _ in rows) / len(rows), 4))


def report(rows, by_role):
    res = {}
    for role, verdicts in by_role.items():
        system = {"full_default": "ice", "bare_vector": "vector", "bare_dated": "vector", "long_context": "long", "long_dated": "long"}
        res[role] = dict(all=agreement(rows, verdicts), **{s: agreement([r for r in rows if r[0] in hs], verdicts) for s, hs in SUITES.items()},
                         by_system={s: agreement([r for r in rows if system[r[2]] == s], verdicts) for s in ("ice", "vector", "long")})
        res[role]["tilt"] = tilt(rows, verdicts, system)
    level = [r for r in res if res[r]["tilt"]["ci95"][0] <= 0 <= res[r]["tilt"]["ci95"][1]]
    near = [r for r in res if res[r]["all"]["minus_muse"] >= -MARGIN]
    return dict(near=near, level=level, judges=res)


def tilt(rows, verdicts, system):
    """Does the judge favour one of the two systems the run compares? Points by which it is more generous than the people to ICE than
    to vector search (its share correct minus theirs, ICE minus vector); answers resampled within each system."""
    sides = {s: [(CORRECT(verdicts[(h, k)]), sum(map(CORRECT, people)) / len(people)) for h, k, cond, _, people in rows
                 if (h, k) in verdicts and system[cond] == s] for s in ("ice", "vector")}
    gift = lambda xs: sum(j - p for j, p in xs) / len(xs)
    rng = random.Random(0)
    boots = sorted(gift(rng.choices(sides["ice"], k=len(sides["ice"]))) - gift(rng.choices(sides["vector"], k=len(sides["vector"]))) for _ in range(5000))
    return dict(ice=round(100 * gift(sides["ice"]), 1), vector=round(100 * gift(sides["vector"]), 1),
                ice_minus_vector=round(100 * (gift(sides["ice"]) - gift(sides["vector"])), 1), ci95=[round(100 * boots[125], 1), round(100 * boots[4874], 1)])


def choose(rounds):
    """Revision 41: the first of round 1 that is near Muse. Revision 42: of round 2, near Muse and level between the systems, the best with people."""
    one = [r for r in ROUNDS[1] if r in rounds["1"]["near"]]
    if one:
        return one[0]
    two = [r for r in ROUNDS[2] if r in rounds.get("2", {}).get("near", ()) and r in rounds["2"]["level"]]
    return max(two, key=lambda r: rounds["2"]["judges"][r]["all"]["agreement"]) if two else None


def main(number):
    os.environ.setdefault("ICE_OPENAI_PAID_USD", "0")          # free allowance only, and stop rather than wait
    os.environ.setdefault("ICE_OPENAI_STOP_AT_CAP", "1")
    rows = sample()
    if number in (3, 4):
        rows = [r for r in rows if r[0] not in H.PRIVATE]
    by_role, pending, unfinished = {}, 0, {}
    for role in ROUNDS[number]:
        if number in (3, 4) and os.environ.get("ICE_MINI_JUDGE_SAVED_ONLY"):
            _saved_only(role)
        by_role[role], p = judge(role, rows)
        pending += p
        unfinished[role] = p
    res = dict(report(rows, by_role), pending=pending)
    print(json.dumps(res, indent=1))
    if pending and not (number in (3, 4) and os.environ.get("ICE_MINI_JUDGE_SAVED_ONLY")):
        return 3
    if number in (3, 4):
        res["unfinished"] = unfinished          # answers a judge left without a verdict (reply cut by its output cap): its failures
        muse = {(h, k): m for h, k, _, m, _ in rows}
        (CHEAP_RESULT if number == 3 else GLM_RESULT).write_text(json.dumps(dict(sample=len(rows), note="synthetic + six people only (the author's left out)",
                                                margin_points=100 * MARGIN, round=res,
                                                muse=report(rows, {"muse": muse})["judges"]["muse"]), indent=1) + "\n")
        return 0
    saved = json.loads(RESULT.read_text()) if RESULT.exists() else {}
    rounds = {**saved.get("rounds", {}), str(number): res}
    muse = {(h, k): m for h, k, _, m, _ in rows}
    out = dict(sample=len(rows), margin_points=100 * MARGIN, rounds=rounds, chosen=choose(rounds) if "1" in rounds else None,
               muse=report(rows, {"muse": muse})["judges"]["muse"])
    RESULT.write_text(json.dumps(out, indent=1) + "\n")
    print("chosen:", out["chosen"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 2))
