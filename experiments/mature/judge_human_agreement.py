#!/usr/bin/env python3
"""Paper 1 (ICE v2, LSREP): how far paper 1's judge agrees with the author's hand scores — asked by the Trust4RSI
reviewers (2026-12-10). Saved data only; no model call.

Hand scores: intermediates/manual_evaluation.json (72 records, a 1-5 score per condition, scored by the author).
Judge scores: intermediates/evaluation_raw.json (the same observations' absolute_scores, paper 1's judge).
Matched by conversation, checkpoint and question. A pair needs both scores (a condition without a judge score —
no saved answer — is left out and counted).

Reported, over all pairs and per condition: exact agreement, agreement within one point, quadratic-weighted kappa,
and the mean of hand minus judge (positive = the judge scored lower than the author).

    uv run --no-sync python experiments/mature/judge_human_agreement.py        # prints; --json writes results/
"""
import argparse
import collections
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
INTER, RESULTS = HERE / "intermediates", HERE / "results"
OUT = RESULTS / "judge_human_agreement.json"
CONDITIONS = ("full_ice_generalist", "vector_rag_baseline_generalist", "full_ice_moe", "vector_rag_moe")


def score(v):
    v = v.get("score") if isinstance(v, dict) else v
    return int(v) if isinstance(v, (int, float)) and 1 <= v <= 5 else None


def qwk(pairs, k=5):
    """Quadratic-weighted Cohen's kappa for ratings 1..k."""
    if not pairs:
        return None
    n = len(pairs)
    obs = [[0] * k for _ in range(k)]
    for a, b in pairs:
        obs[a - 1][b - 1] += 1
    ra = [sum(row) for row in obs]
    rb = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    num = den = 0.0
    for i in range(k):
        for j in range(k):
            w = (i - j) ** 2 / (k - 1) ** 2
            num += w * obs[i][j]
            den += w * ra[i] * rb[j] / n
    return 1 - num / den if den else None


def summary(pairs):
    n = len(pairs)
    if not n:
        return dict(pairs=0)
    return dict(pairs=n,
                exact=round(sum(a == b for a, b in pairs) / n, 4),
                within_one=round(sum(abs(a - b) <= 1 for a, b in pairs) / n, 4),
                qwk=round(qwk(pairs), 4),
                hand_minus_judge=round(sum(a - b for a, b in pairs) / n, 4))


def agreement(manual, raw):
    judged = {(r["conversation_id"], r["checkpoint_id"], r["question"].strip()): r.get("absolute_scores") or {}
              for r in raw}
    pairs, unmatched, missing = collections.defaultdict(list), 0, collections.Counter()
    for m in manual:
        j = judged.get((m["conversation_id"], m["checkpoint_id"], m["question"].strip()))
        if j is None:
            unmatched += 1
            continue
        for c in CONDITIONS:
            h, s = score(m["absolute_scores"].get(c)), score(j.get(c))
            if h is None or s is None:
                missing[c] += 1
                continue
            pairs[c].append((h, s))
    every = [p for c in CONDITIONS for p in pairs[c]]
    return dict(records=len(manual), unmatched_records=unmatched, pairs_left_out=dict(missing),
                all=summary(every), by_condition={c: summary(pairs[c]) for c in CONDITIONS})


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--json", action="store_true", help=f"also write {OUT.relative_to(HERE.parents[1])}")
    args = ap.parse_args()
    manual = json.loads((INTER / "manual_evaluation.json").read_text())
    raw = json.loads((INTER / "evaluation_raw.json").read_text())
    report = agreement(manual, raw)
    print(json.dumps(report, indent=1))
    if args.json:
        RESULTS.mkdir(exist_ok=True)
        OUT.write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main()
