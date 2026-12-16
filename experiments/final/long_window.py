"""Which questions' evidence long context really held: read from its saved prompts, not from a distance in tokens (2026-12-16; no model call).

FINAL's split into "inside" and "beyond" the 256K window used the packed turns where they were at hand and otherwise the rule "at most 256,000
tokens of conversation back" (experiments/z2/scoring.py). The dated prompts were graded with the second rule. Dates make every turn longer, so those
prompts reach less far back than 256,000 tokens of plain conversation, and 82 questions called "inside" had evidence the prompt did not hold. They
counted against long context. union.py reads this file, so every table of the papers uses the turns the prompt holds.

    uv run --no-sync python experiments/final/long_window.py      writes experiments/final/results/LONG_WINDOW.json
                                                                  {"h|ask": [first turn in the prompt, "in" | "out" | null]}
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402


def packed_from(h):
    """{ask: first turn in long context's saved prompt}, dated reads."""
    out = {}
    for d in sorted(U.FINAL.glob(f"local-read*-{h}/units/long_dated")):
        for path in sorted(d.glob("*.json")):
            u = json.loads(path.read_text())
            turns = [t for p in (u.get("stage") or {}).get("selected") or [] for t in R.source_turns(p)]
            if turns:
                out.setdefault(u["ask"]["id"], min(turns))
    return out


def side(occurrence, first):
    """in | out | None (nothing cited): does the prompt hold every turn the key cites for the value that holds now?"""
    turns = [c["turn"] for c in (occurrence.get("reference") or {}).get("citations") or []
             if c.get("current", True) and isinstance(c.get("turn"), int) and c["turn"] <= occurrence["checkpoint_turn"]]
    return None if not turns else "out" if min(turns) < first else "in"


def main():
    out = {}
    for h in (*U.REAL, *U.PRIVATE, *U.SYNTHETIC):
        occ = E.keys(h)
        out.update({f"{h}|{ask}": [first, side(occ[ask], first)] for ask, first in packed_from(h).items() if ask in occ})
    U.LONG_WINDOW.write_text(json.dumps(out, indent=0, sort_keys=True) + "\n")
    print(len(out), "questions", Counter(s for _, s in out.values()))


if __name__ == "__main__":
    main()
