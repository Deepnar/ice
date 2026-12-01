"""The second judge checked against the maintainer: Claude Haiku 5.5 (FINAL's cross-family judge, pre-registration
revision 20) grades the same 162 answers of the blind human sample with grade.py's own prompt and inputs, so
both judges carry a human-measured agreement (2026-12-01; the cross-judge subset was run unqualified).

    uv run --no-sync python experiments/final/human_sample_second_judge.py
writes logs/final-run-main/human-sample/second-judge.json (read by all_results.py, Part D1); calls kept in
logs/final-run-main/human-sample/haiku/<history>/grade-raw.jsonl (durable, resumable).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import human_sample as H  # noqa: E402
from experiments.z2 import grade as G  # noqa: E402

JUDGE = "haiku"
OUT = H.OUT / "haiku"


def ask_for(history):
    from experiments.lme.cloud_provider import load_selected_env
    from experiments.z2 import ledger_merge as M
    from experiments.z2.profiles import generator, metadata
    load_selected_env()

    def refresh():
        load_selected_env()
        return generator(JUDGE).generate
    (OUT / history).mkdir(parents=True, exist_ok=True)
    return G.judge_caller(M.Calls(OUT / history / "grade-raw.jsonl"), G.waiting(generator(JUDGE).generate, refresh),
                          metadata(JUDGE), history, role=JUDGE)


def grade_sample(key):
    """{answer key: Haiku's verdict} for every sampled answer, history by history."""
    by = {}
    for k in key.values():
        by.setdefault(k["history"], set()).add(k["key"])
    out, pending = {}, 0
    for h, keys in sorted(by.items()):
        ctx = [c for k, c in H.contexts(h).items() if k in keys]
        graded, p = G.grade_answers(ctx, OUT / h, ask_for(h), dates=G.turn_dates(h))
        pending += p
        out.update({f"{h}|{k}": v for k, v in graded.items()})
        print(f"{h}: {len(ctx)} answers, pending {p}", flush=True)
    return out, pending


def main():
    key = json.loads((H.OUT / "key.json").read_text())
    human = json.loads((H.OUT / "verdicts.json").read_text())
    haiku, pending = grade_sample(key)
    correct = lambda g: "correct" if g == "correct" else "not correct"
    pairs = {s: dict(haiku_human=[], muse_human=[], haiku_muse=[]) for s in ("never_said", "invented", "none", "all")}
    three = []
    for item, k in key.items():
        hg = (human.get(item) or {}).get("grade")
        v = haiku.get(f"{k['history']}|{k['key']}") or {}
        if v.get("status") != "graded" or hg not in H.GRADES:
            continue
        for s in (k["stratum"], "all"):
            pairs[s]["haiku_human"].append((correct(v["grade"]), correct(hg)))
            pairs[s]["muse_human"].append((correct(k["judge_grade"]), correct(hg)))
            pairs[s]["haiku_muse"].append((correct(v["grade"]), correct(k["judge_grade"])))
        if v["grade"] in H.GRADES:
            three.append((v["grade"], hg))
    res = dict(judge=JUDGE, graded=sum(1 for v in haiku.values() if v.get("status") == "graded"), pending=pending,
               correct_vs_not={s: {p: H.summarise(xs) for p, xs in ps.items()} for s, ps in pairs.items()},
               three_grades_haiku_human=H.summarise(three),
               haiku_by_human={j: {h: sum(1 for a, b in three if a == j and b == h) for h in H.GRADES} for j in H.GRADES})
    (H.OUT / "second-judge.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({s: {p: (x.get("n"), x.get("agreement"), x.get("kappa")) for p, x in ps.items()}
                      for s, ps in res["correct_vs_not"].items()}, indent=1))
    return 3 if pending else 0


if __name__ == "__main__":
    raise SystemExit(main())
