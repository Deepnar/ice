"""S9's answered "without the reranking model" row, with and without the questions it left empty (paper 2 reviews 2 and 3, 2026-12-19; saved grades and reads, no model).

Switching the reranker off also switches off the rescue of a question the fetch decision held back (TRAPS 183), so some prompts get no memory
at all. Here: how many S9 questions had no memory without the reranker but had it in whole ICE (no fading, `full`), and ICE without the
reranker minus whole ICE on all paired questions and on the questions that still got memory. Paired as parts.py (per question once, intervals
over questions, the same seed).

    uv run --no-sync python experiments/final/s9_gate.py     writes experiments/final/results/S9_GATE.json
"""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.final import union as U  # noqa: E402
from experiments.final.parts import paired  # noqa: E402

UNITS = U.FINAL / "local-read-S9" / "units"


def empty(cond, ask):
    for name in (hashlib.sha256(ask.encode()).hexdigest()[:24], ask):
        p = UNITS / cond / f"{name}.json"
        if p.exists():
            return not (json.loads(p.read_text())["stage"].get("selected") or [])
    return None


def main():
    whole, off, whole_kept, off_kept, newly = {}, {}, {}, {}, []
    for ask, q in U.per_question(U.FINAL / "grade-S9").items():
        o = q["outcomes"]
        a, b = (o.get("full") or {}).get("m1"), (o.get("loo_rerank") or {}).get("m1")
        if a is None or b is None:
            continue
        k = f"S9|{ask}"
        whole[k], off[k] = a, b
        if empty("loo_rerank", ask) and not empty("full", ask):
            newly.append((a, b))
        else:
            whole_kept[k], off_kept[k] = a, b
    res = dict(asked=len(whole), newly_empty=len(newly), newly_empty_right_whole=sum(a for a, _ in newly),
               newly_empty_right_off=sum(b for _, b in newly),
               empty_off=sum(bool(empty("loo_rerank", a.split("|", 1)[1])) for a in whole),
               empty_whole=sum(bool(empty("full", a.split("|", 1)[1])) for a in whole),
               all=paired(off, whole), with_memory=paired(off_kept, whole_kept))
    (U.OUT / "S9_GATE.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if not isinstance(v, dict)}),
          "all", round(100 * res["all"]["diff"], 1), res["all"]["ci95"], "with memory", round(100 * res["with_memory"]["diff"], 1), res["with_memory"]["ci95"])


if __name__ == "__main__":
    main()
