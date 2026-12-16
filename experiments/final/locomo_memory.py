"""Why LoCoMo hardly notices how much memory the model is shown (2026-12-16; no model call, saved retrievals and judgements only; exploratory).

ICE at its own budget and at 2,000 tokens, plain vector search with dates at 2,000: how many words the answer key has, how many tokens the evidence itself takes, how often that evidence was in
the prompt, how high it was ranked, and how often the answer was accepted (Mem0's J, GPT-4o-mini answering) with the evidence there and without it. Never-answerable questions (category 5) are not in J.

    uv run --no-sync python experiments/final/locomo_memory.py      writes experiments/final/results/LOCOMO_MEMORY.json
"""
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import score_moves as M  # noqa: E402
from src.memory.tokens import count as count_tokens  # noqa: E402

CATEGORY = {1: "several turns (1)", 2: "time (2)", 3: "open-ended (3)", 4: "one turn (4)"}


def main():
    data = json.loads((ROOT / "logs/g28_candidate/locomo10.json").read_text())
    said = {c["sample_id"]: {t["dia_id"]: t["text"] for k, s in c["conversation"].items() if isinstance(s, list) for t in s} for c in data}
    scored = {"ICE": M.locomo("locomo-j-official/j.jsonl", "full_default", "j"), "ICE, 2K": M.locomo("locomo-j-official/j.jsonl", "full_b2000", "j")}
    cond = {"ICE": "full_default", "ICE, 2K": "full_b2000"}
    keys, rows = {}, defaultdict(dict)
    for c in data:
        conv = c["sample_id"]
        occ = {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o for o in json.loads((ROOT / "logs/final-locomo" / conv / "occurrences.json").read_text())}
        for ask, o in occ.items():
            keys[ask] = o
            ev = R.cited(o)
            for s, name in cond.items():
                pieces = R.ranking(M.F / f"local-read-LOCOMO-{conv}", name, ask)
                if pieces is None or not ev or (f"LOCOMO-{conv}", ask) not in scored[s]:
                    continue
                found = len(set().union(*pieces) & ev) / len(ev) if pieces else 0.0
                rank = next((i for i, p in enumerate(pieces, 1) if p & ev), None)
                rows[s][(conv, ask)] = (found, rank, scored[s][(f"LOCOMO-{conv}", ask)])
    qa = [(c["sample_id"], q) for c in data for q in c["qa"] if q["category"] in CATEGORY]
    texts = [[said[conv][e] for e in q["evidence"] if e in said[conv]] for conv, q in qa]
    res = dict(questions=len(qa), answer_words=statistics.median(len(str(q["answer"]).split()) for _, q in qa),
               answer_words_at_most_five=round(sum(len(str(q["answer"]).split()) <= 5 for _, q in qa) / len(qa), 4),
               evidence_tokens=dict(zip(("median", "p95"), (lambda v: (statistics.median(v), v[int(.95 * len(v))]))(sorted(count_tokens(" ".join(t)) for t in texts if t)))))
    share = lambda v: round(sum(v) / len(v), 4) if v else None
    for s, r in rows.items():
        v = list(r.values())
        res[s] = dict(questions=len(v), found=share([x[0] for x in v]), all_found=share([x[0] == 1 for x in v]), none_found=share([x[0] == 0 for x in v]),
                      first_in_top={k: share([x[1] is not None and x[1] <= k for x in v]) for k in (1, 5, 10)},
                      j_all=dict(n=sum(x[0] == 1 for x in v), j=share([x[2] for x in v if x[0] == 1])), j_part=dict(n=sum(0 < x[0] < 1 for x in v), j=share([x[2] for x in v if 0 < x[0] < 1])),
                      j_none=dict(n=sum(x[0] == 0 for x in v), j=share([x[2] for x in v if x[0] == 0])),
                      j_by_first_rank={n: dict(n=len(g), j=share(g)) for n, g in ((n, [x[2] for x in v if x[1] and a <= x[1] <= b]) for n, a, b in (("1", 1, 1), ("2-5", 2, 5), ("6-10", 6, 10), ("11+", 11, 10**6)))})
    (ROOT / "experiments/final/results/LOCOMO_MEMORY.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
