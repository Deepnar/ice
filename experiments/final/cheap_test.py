"""Which cheap OpenRouter model reads well enough to answer the deferred runs? (maintainer, 2026-12-20; docs/DEFERRED_RUNS.md)

100 of the six people's asks, drawn once (seed 0, spread over the six), each with ICE's prompt (full_default) and dated vector
search's (bare_dated) from FINAL's own read (local-read-real-<h>): the very prompts Muse 1.2 answered. Each candidate answers them
(experiments/z2/answers.py, capped by experiments/z2/openrouter_route.py); gpt56terra grades every candidate's answers and Muse's on the
same prompts (verdicts only, free allowance). Six people only: a public log, no private text leaves the machine.

    uv run --no-sync python experiments/final/cheap_test.py plan      # copies the 200 units into logs/final-run-main/cheap-units-<h>
    uv run --no-sync python experiments/final/cheap_test.py report    # results/CHEAP_TEST.{json,md}
Run through the runner: `run --name main --lane cheap --only cheap-...` (logs/run-commands/24-cheap-test.sh).
"""
import json
import random
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

RUN = ROOT / "logs/final-run-main"
SIX = ("NOVEL", "STUDENT", "DEMAND", "STORY", "CIRCUIT", "VIDEO")
CONDITIONS = ("full_default", "bare_dated")
NAMES = {"full_default": "ICE", "bare_dated": "vector"}
N, SEED = 100, 0
ROLES = ("or-qwen37flash", "or-hy4flash", "or-qwen4a3b")
PLAN = RUN / "cheap-units-plan.json"
OUT = ROOT / "experiments/final/results/CHEAP_TEST"


def units_dir(h):
    return RUN / f"cheap-units-{h}"


def plan():
    rng, chosen = random.Random(SEED), {}
    share = [N // len(SIX) + (i < N % len(SIX)) for i in range(len(SIX))]
    for h, k in zip(SIX, share):
        src = RUN / f"local-read-real-{h}" / "units"
        both = sorted(set(p.name for p in (src / CONDITIONS[0]).glob("*.json")) & set(p.name for p in (src / CONDITIONS[1]).glob("*.json")))
        chosen[h] = sorted(rng.sample(both, k))
        for cond in CONDITIONS:
            dest = units_dir(h) / "units" / cond
            dest.mkdir(parents=True, exist_ok=True)
            for name in chosen[h]:
                shutil.copy2(src / cond / name, dest / name)
    PLAN.write_text(json.dumps(dict(seed=SEED, n=N, conditions=CONDITIONS, units=chosen), indent=1) + "\n")
    print(f"{sum(map(len, chosen.values()))} asks x {len(CONDITIONS)} prompts copied: {PLAN.relative_to(ROOT)}")


def judge():
    """The judge of the answerer test: ICE_CHEAP_JUDGE (a cheap judge that passed round 3), else gpt56terra."""
    import os
    return os.environ.get("ICE_CHEAP_JUDGE", "").strip() or "gpt56terra"


def grade_key(who, h):
    j = judge()
    return f"grade-cheap-{who}-{h}" + ("" if j == "gpt56terra" else f"-by-{j}")


PLAN20 = RUN / "cheap20-units-plan.json"
NOTHINK = "or-qwen4a3b-nothink"
LOW = "or-qwen4a3b-low"


def plan20():
    """The thinking-off check (maintainer, 20 Dec): 20 of the 100 asks (seed 13; 4 of NOVEL and STORY, 3 of the others), ICE's and
    vector's prompts, into cheap20-units-<h>: answered by Qwen4 with thinking off and read by hand beside its thinking answers."""
    rng, chosen = random.Random(13), {}
    for h in SIX:
        names = sorted(p.name for p in (units_dir(h) / "units" / "full_default").glob("*.json"))
        chosen[h] = sorted(rng.sample(names, 4 if h in ("NOVEL", "STORY") else 3))
        for cond in CONDITIONS:
            dest = RUN / f"cheap20-units-{h}" / "units" / cond
            dest.mkdir(parents=True, exist_ok=True)
            for name in chosen[h]:
                shutil.copy2(units_dir(h) / "units" / cond / name, dest / name)
    PLAN20.write_text(json.dumps(dict(seed=13, conditions=CONDITIONS, units=chosen), indent=1) + "\n")
    print(f"{sum(map(len, chosen.values()))} asks x {len(CONDITIONS)} prompts: {PLAN20.relative_to(ROOT)}")


def grades(who, h):
    path = RUN / grade_key(who, h) / "grades.json"
    if not path.exists():
        return {}
    return {k: v.get("grade") for k, v in json.loads(path.read_text())["graded"].items() if v.get("status") == "graded"}


def paired(a, b, rng):
    """a, b: {key: 0/1} on shared keys -> (diff in points, 95% interval), questions resampled."""
    keys = sorted(set(a) & set(b))
    if not keys:
        return None
    d = [a[k] - b[k] for k in keys]
    boots = sorted(sum(rng.choice(d) for _ in d) / len(d) for _ in range(5000))
    return dict(n=len(keys), diff=round(100 * sum(d) / len(d), 1), ci95=[round(100 * boots[125], 1), round(100 * boots[4874], 1)])


def spend():
    from experiments.z2 import openrouter_route as R
    path = R.LEDGER
    return json.loads(path.read_text()).get("by_model", {}) if path.exists() else {}


def tokens(role):
    n_in = n_out = n = 0
    for h in SIX:
        path = RUN / f"cheap-answers-{role}-{h}" / "answers.jsonl"
        for line in path.read_text().splitlines() if path.exists() else []:
            u = (json.loads(line).get("usage") or {})
            n_in += u.get("prompt_tokens") or 0
            n_out += u.get("completion_tokens") or 0
            n += 1
    return dict(answers=n, input_tokens=n_in, output_tokens=n_out)


def report():
    from experiments.z2 import openrouter_route as R
    rng, res = random.Random(0), {}
    right = lambda g: 1 if g == "correct" else 0
    every = {who: {k: right(g) for h in SIX for k, g in grades(who, h).items()} for who in ("muse", *ROLES)}
    for who, verdicts in every.items():
        row = dict(graded=len(verdicts))
        for cond in CONDITIONS:
            mine = {k: v for k, v in verdicts.items() if k.startswith(cond + "|")}
            row[NAMES[cond]] = round(100 * sum(mine.values()) / len(mine), 1) if mine else None
            if who != "muse":
                row[f"{NAMES[cond]}_minus_muse"] = paired(mine, {k: v for k, v in every["muse"].items() if k.startswith(cond + "|")}, rng)
        ice = {k.split("|", 1)[1]: v for k, v in verdicts.items() if k.startswith("full_default|")}
        vec = {k.split("|", 1)[1]: v for k, v in verdicts.items() if k.startswith("bare_dated|")}
        row["ice_minus_vector"] = paired(ice, vec, rng)          # the gap the paper measures: does this reader keep Muse's?
        if who != "muse":
            row.update(tokens(who), cost_usd=round(spend().get(R.MODELS[who], 0.0), 4), family=R.FAMILY[who], model=R.MODELS[who])
        res[who] = row
    data = dict(plan=json.loads(PLAN.read_text()) if PLAN.exists() else None, judge=judge(), systems=res)
    OUT.with_suffix(".json").write_text(json.dumps(data, indent=1) + "\n")
    fmt = lambda p: "—" if not p else f"{p['diff']:+.1f} [{p['ci95'][0]:+.1f}, {p['ci95'][1]:+.1f}]"
    lines = [f"# Cheap answerers on 100 of the six people's asks (Z4, exploratory; judge {judge()})", "",
             "Written by `experiments/final/cheap_test.py`; do not edit by hand. The same prompts Muse 1.2 answered in FINAL (ICE and dated "
             "vector search, full budget). Share graded correct.", "",
             "| answerer | graded | ICE | vector | ICE minus vector | ICE minus Muse | vector minus Muse | tokens in / out | cost |",
             "|---|---|---|---|---|---|---|---|---|"]
    for who, r in res.items():
        cost = "" if who == "muse" else f"${r['cost_usd']:.3f}"
        toks = "" if who == "muse" else f"{r['input_tokens']:,} / {r['output_tokens']:,}"
        lines.append(f"| {'Muse 1.2 (FINAL)' if who == 'muse' else r['model']} | {r['graded']} | {r['ICE']} | {r['vector']} | "
                     f"{fmt(r.get('ice_minus_vector'))} | {fmt(r.get('ICE_minus_muse'))} | {fmt(r.get('vector_minus_muse'))} | {toks} | {cost} |")
    OUT.with_suffix(".md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    {"plan": plan, "plan20": plan20, "report": report}[sys.argv[1] if len(sys.argv) > 1 else "report"]()
