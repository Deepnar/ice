"""Why each wrong answer was wrong — every system's misses on LSREP sorted into causes, with counts (paper 2 §6,
paper 3 §4). Counts only; no answer or conversation text is written (private histories included).

A miss is an answer the judge did not call correct (ACC = 0). Each is put in the FIRST cause that fits:
  never-said, advice      a never-said question that is an advice request (ALL_RESULTS D4) — the answer helped
  never-said, recall      a never-said recall question answered with a confident claim instead of declining
  outdated                the answer gave a superseded value as current
  memory missed           a cited turn never reached the prompt (no retrieved piece's source turn, not a recent turn)
  misread                 every cited turn was in the prompt, and the answer was still not correct
  no citation             the question cites no turn (cannot be sorted by evidence)
Evidence reach uses each answer's saved context: the turns its prompt carried (recent turns by their tags,
retrieved pieces by their source turns) — the same rule as claim_recheck.seen_turns. Long context and recent
only are read from their windows the same way.

    uv run --no-sync python experiments/paper_shared/failure_taxonomy.py
writes experiments/paper_shared/generated/failure_taxonomy.json (read by generate_numbers.py)
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final.all_results import ADVICE_NEGATIVES  # noqa: E402
from experiments.final.claim_recheck import seen_turns  # noqa: E402
from experiments.final.retrieval_at_k import cited, occurrences  # noqa: E402

FINAL, Z4 = ROOT / "logs/final-run-main", ROOT / "logs/z4-run-main"
OUT = ROOT / "experiments/paper_shared/generated/failure_taxonomy.json"
SUITES = {"synthetic (S1–S7, S9)": ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"),
          "private (A, SW, LAP, ICE2, B)": ("A", "SW", "LAP", "ICE2", "B")}
MAIN = ("full_default", "bare_vector", "long_context", "recent_only")
SYSTEMS = ("mem0", "amem", "graphiti")
CAUSES = ("never-said, advice", "never-said, recall", "outdated", "memory missed", "misread", "no citation")


def cause(ask, h, cond, q, o, occ, units):
    if q["never_said"]:
        idx = int(ask.split(":NEG")[1][:2]) if ":NEG" in ask else None
        return "never-said, advice" if idx is not None and idx in ADVICE_NEGATIVES.get(h, ()) else "never-said, recall"
    if o.get("outdated"):
        return "outdated"
    ev = cited(occ.get(ask) or {})
    if not ev:
        return "no citation"
    cp = int(ask.split("@")[1].split("#")[0])
    seen = seen_turns(units, f"{cond}|{ask}", cp)
    if seen is None:
        return "no citation"
    return "misread" if ev <= set(seen) else "memory missed"


def main():
    res = {}
    for suite, hs in SUITES.items():
        counts = collections.defaultdict(collections.Counter)
        for h in hs:
            occ = occurrences(h)
            pq = json.loads((FINAL / f"grade-{h}" / "report.json").read_text())["scoring"]["per_question"]
            z4 = {s: json.loads((Z4 / f"grade-z4-{s}-{h}" / "report.json").read_text())["scoring"]["per_question"]
                  for s in SYSTEMS if (Z4 / f"grade-z4-{s}-{h}" / "report.json").exists()}
            for ask, q in pq.items():
                for cond in MAIN:
                    o = q["outcomes"].get(cond)
                    if o and o.get("m1") is False:
                        counts[cond][cause(ask, h, cond, q, o, occ, FINAL / f"local-read-{h}")] += 1
                for s, spq in z4.items():
                    o = (spq.get(ask) or {}).get("outcomes", {}).get(s)
                    if o and o.get("m1") is False:
                        counts[s][cause(ask, h, s, q, o, occ, Z4 / f"local-z4-wrap-{s}-{h}")] += 1
        res[suite] = {c: {k: counts[c].get(k, 0) for k in CAUSES} | {"misses": sum(counts[c].values())}
                      for c in MAIN + SYSTEMS if counts.get(c)}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    for suite, conds in res.items():
        print(suite)
        for c, x in conds.items():
            print(f"  {c:13} misses {x['misses']:4} · " + " · ".join(f"{k} {x[k]}" for k in CAUSES))


if __name__ == "__main__":
    main()
