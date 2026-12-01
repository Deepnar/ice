"""The private never-said questions checked again: does the conversation answer them? (2026-12-01)

Each private never-said question was written by one model and checked by another that saw only the 8 nearest
ledger entries and the 8 nearest original passages (questions.negative_families); the blind human check found
some answered by the conversation (ALL_RESULTS D5: items 012, 157, 062/065, 105). This asks the judge of record
(Muse 1.3) the ORIGINAL check's prompt (questions.NEG_CHECK_SYSTEM), word for word, shown far more: the
question's NEAREST_ENTRIES ledger entries and NEAREST_PASSAGES original passages up to its checkpoint (by
meaning and by shared words, as grade.py searches). A question found answered is dropped from scoring in
the sensitivity table of ALL_RESULTS D5b; the pre-registered numbers stay as they are.

    uv run --no-sync python experiments/final/never_said_recheck.py
writes logs/final-run-main/never-said-recheck/{raw.jsonl, verdicts.json}
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.z2 import grade as G  # noqa: E402

FINAL = ROOT / "logs/final-run-main"
OUT = FINAL / "never-said-recheck"
PRIVATE = {"A": "logs/final-questions", "SW": "logs/final-questions", "LAP": "logs/final-questions",
           "ICE2": "logs/final-questions", "B": "logs/z2-questions-final"}
NEAREST_ENTRIES, NEAREST_PASSAGES = 16, 40


def questions(h):
    occ = json.loads((ROOT / PRIVATE[h] / h / "occurrences.json").read_text())
    return [(f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}", o["question"], o["checkpoint_turn"])
            for o in occ if o.get("expected_abstention")]


def evidence(h, items):
    """{ask id: (passages, entries)} — the question's nearest original passages and ledger entries."""
    import numpy as np
    from experiments.final.claim_recheck import ledger_of
    from experiments.z2 import questions as Q
    from experiments.z2.ledger import load_history
    rows, vectors = Q.passage_index(load_history(h), cache=FINAL / f"grade-{h}" / "claim-passages.npz")
    vectors = np.asarray(vectors)
    vectors = vectors / (np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-12)
    words = [G._words(t) for _, _, t in rows]
    ledger = ledger_of(h)
    qv = Q.embed([q for _, q, _ in items])
    out = {}
    for (ask, q, cp), v in zip(items, qv):
        v = np.asarray(v) / (np.linalg.norm(v) + 1e-12)
        within = [i for i, (t, _, _) in enumerate(rows) if t <= cp]
        by_vec = sorted(within, key=lambda i: -float(vectors[i] @ v))[:NEAREST_PASSAGES]
        mine = G._words(q)
        by_word = sorted((i for i in within if mine & words[i]), key=lambda i: (-len(mine & words[i]), i))[:NEAREST_PASSAGES]
        shown = G.in_turn([by_vec, by_word], NEAREST_PASSAGES)
        live = [e for e in ledger if e["valid_from_turn"] <= cp]
        ents = sorted(live, key=lambda e: -G._overlap(q, e["value"]))[:NEAREST_ENTRIES]
        out[ask] = ([dict(id=f"O{n}", text=f"[turn {rows[i][0]} · {rows[i][1]}] {rows[i][2]}") for n, i in enumerate(shown)],
                    [dict(id=f"L{n}", text=e["value"]) for n, e in enumerate(ents)])
    return out


def main():
    from experiments.z2.questions import NEG_CHECK_SYSTEM
    OUT.mkdir(parents=True, exist_ok=True)
    from experiments.lme.cloud_provider import load_selected_env
    from experiments.z2 import ledger_merge as M
    from experiments.z2.profiles import generator, metadata
    load_selected_env()
    ask = G.judge_caller(M.Calls(OUT / "raw.jsonl"), G.waiting(generator(G.JUDGE).generate), metadata(G.JUDGE),
                         "never-said-recheck", role=G.JUDGE)
    verdicts = {}
    for h in PRIVATE:
        items = questions(h)
        ev = evidence(h, items)
        for a, q, cp in items:
            passages, entries = ev[a]
            reply = ask(NEG_CHECK_SYSTEM, json.dumps(dict(QUESTION=q, PASSAGES=entries + passages), ensure_ascii=False)) or {}
            verdicts[f"{h}|{a}"] = dict(question=q, checkpoint=cp, answered=reply.get("answered"),
                                        by=reply.get("by"), reason=reply.get("reason"))
            print(f"{h} {a}: answered={reply.get('answered')}", flush=True)
    (OUT / "verdicts.json").write_text(json.dumps(verdicts, indent=1, ensure_ascii=False) + "\n")
    n = sum(v["answered"] is True for v in verdicts.values())
    print(f"{len(verdicts)} questions · answered by the conversation: {n} · not answered: "
          f"{sum(v['answered'] is False for v in verdicts.values())} · no verdict: {sum(v['answered'] is None for v in verdicts.values())}")


if __name__ == "__main__":
    main()
