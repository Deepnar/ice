"""What LSREP's questions are made of, and what fills a prompt: plain counts of the test itself, not a result (2026-12-16; no model call).

Per suite: how long a question is, how many items its key requires and how many turns it cites, how many questions ask for a fact that has a replaced value, how often one question is
asked, and what comes before the memory in every prompt (instructions and recent turns, from PAYLOAD). The kinds of question are counted in UNION (types), whose words in BREAKDOWNS.

    uv run --no-sync python experiments/final/what_is_asked.py      writes experiments/final/results/WHAT_IS_ASKED.json
"""
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402

GROUPS = {"six people": U.REAL, "private": U.PRIVATE, "synthetic": U.SYNTHETIC, "all": U.REAL + U.PRIVATE + U.SYNTHETIC}


def rows(h):
    occ = E.keys(h)
    for ask in sorted({a for folder, conds in U.sources(h) if "full_default" in conds for a in U.per_question(folder)}):
        o = occ[ask]
        ref, never = o.get("reference") or {}, bool(o.get("expected_abstention"))
        yield dict(family=f"{h}|{o['family']}", words=len(o["question"].split()), never=never, items=len(ref.get("required") or []), turns=len(R.cited(o) or ()),
                   changed=bool(ref.get("superseded")))


def summary(got):
    keyed = [r for r in got if not r["never"]]
    asked = Counter(r["family"] for r in got)
    return dict(asked=len(got), questions=len(asked), never=sum(r["never"] for r in got), words=statistics.median(r["words"] for r in got),
                items_mean=round(statistics.mean(r["items"] for r in keyed), 4), turns_mean=round(statistics.mean(r["turns"] for r in keyed), 4),
                several_turns=round(sum(r["turns"] > 1 for r in keyed) / len(keyed), 4), most_turns=max(r["turns"] for r in keyed),
                replaced=round(sum(r["changed"] for r in keyed) / len(keyed), 4), replaced_n=sum(r["changed"] for r in keyed),
                times_mean=round(len(got) / len(asked), 4), times_most=max(asked.values()))


def main():
    per = {h: list(rows(h)) for h in GROUPS["all"]}
    res = {g: summary([r for h in hs for r in per[h]]) for g, hs in GROUPS.items()}
    (ROOT / "experiments/final/results/WHAT_IS_ASKED.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
