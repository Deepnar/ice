"""Made-up claims, side table: STORY and NOVEL only, the five systems (maintainer 2026-12-20).

The deferred runs' first grading (GLM 5.3 Flash, default thinking, full grading) finished its claim check on STORY and NOVEL for all five
systems before it was stopped for cost; everything else is graded right/wrong only. Per system, on those answers:
  flagged     an answer with at least one claim the checker called invented
  rechecked   the same after sca_recheck's mechanical rule withdraws flags whose details all occur in the chat before the question
  calibrated  each kept flag real with the human-measured rate (ALL_RESULTS D2: 10 of the 82 flags the recheck keeps are real);
              an answer counts 1 - (1 - p)^kept, the expected share holding a real invention (Part D3's method)
Reader Qwen4 35B A3B (low thinking): its own set-up, never mixed with FINAL's Muse numbers.

    uv run --no-sync python experiments/final/claims_side.py     writes experiments/final/results/CLAIMS_SIDE.{json,md}
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final.sca_recheck import CHECKPOINT, Conversation, details  # noqa: E402

RUN = ROOT / "logs/final-run-main"
PEOPLE = ("STORY", "NOVEL")
P_REAL = 10 / 82                    # ALL_RESULTS D2: kept flags that are real (the maintainer's labels)
NAMES = {"full_default": "ICE", "bare_dated": "vector", "mem0": "Mem0", "amem": "A-Mem", "graphiti": "Graphiti"}
OUT = ROOT / "experiments/final/results/CLAIMS_SIDE"


def main():
    t = collections.defaultdict(lambda: collections.defaultdict(float))
    for h in PEOPLE:
        conv = Conversation(h)
        for k in ("real", "mem0", "amem", "graphiti"):
            for key, g in json.loads((RUN / f"grade-dfr-{k}-{h}" / "grades.json").read_text())["graded"].items():
                cond, ask = key.split("|", 1)
                if cond not in NAMES or g.get("status") != "graded":
                    continue
                m = CHECKPOINT.search(ask)
                text = conv.upto(int(m.group(1)) if m else len(conv.turns))
                inv = [c for c, v in (g.get("claims") or {}).items() if v == "confirmed_invented"]
                kept = [c for c in inv if not (details(c) and all(x in text for x in details(c)))]
                s = t[NAMES[cond]]
                s["answers"] += 1
                s["flagged"] += bool(inv)
                s["rechecked"] += bool(kept)
                s["calibrated"] += 1 - (1 - P_REAL) ** len(kept)
                s["flags"] += len(inv)
                s["flags_kept"] += len(kept)
    res = {k: {m: round(v, 4) for m, v in s.items()} for k, s in t.items()}
    OUT.with_suffix(".json").write_text(json.dumps(dict(people=PEOPLE, p_real=P_REAL, systems=res), indent=1) + "\n")
    md = ["# Made-up claims, side table (STORY and NOVEL)", "", "Written by `experiments/final/claims_side.py`; do not edit by hand. "
          "Reader Qwen4 35B A3B, claim check GLM 5.3 Flash; per answer.", "",
          "| system | answers | % with an 'invented' flag | % after the mechanical recheck | % with a real invention (human-calibrated) |",
          "|---|---|---|---|---|"]
    for k in ("ICE", "vector", "A-Mem", "Mem0", "Graphiti"):
        s = res[k]
        md.append(f"| {k} | {int(s['answers'])} | {100 * s['flagged'] / s['answers']:.1f} | {100 * s['rechecked'] / s['answers']:.1f} | "
                  f"{100 * s['calibrated'] / s['answers']:.1f} |")
    OUT.with_suffix(".md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
