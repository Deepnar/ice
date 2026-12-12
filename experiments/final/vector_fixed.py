"""Plain vector search at a FIXED memory budget, dated (pre-registration revision 38, maintainer 2026-12-04).

FINAL's plain vector search was given ICE's own retrieval ceiling at each question (about 11,750 tokens at turn 25,
34,300 from about turn 600), so its budget followed ICE's formula. This gives it one budget for every question, set by
nobody's formula: 30,000 tokens. Everything else is FINAL's vector search, as dated (revision 33): whole messages
before the recent turns, the same embedder (ICE's, Qwen3-Embedding-0.6B) on the plain text, cosine order, a piece that
no longer fits is passed over (bare_vector.select), each piece opened by the stamp ICE's prompts show for that turn
(dated_baselines.stamps) and the stamp counted in the budget, in FINAL's prompt (read_passes.bare_messages over the
saved recent-turns prompt). Condition `bare_dated_b30000`.

FINAL saved only the pieces it packed (up to ICE's budget), so the ranking is made again, not cut: re-embedding moved
scores by up to 0.004 and swapped near-ties (vector_2k.py, 2026-12-02). Checked on every question before anything is
written: ranked afresh and packed at FINAL's budget without stamps, the pieces must match FINAL's saved ones (mean
overlap of at least MIN_OVERLAP over the history, every question reported); FINAL's own undated prompt is rebuilt from
its saved pieces byte for byte (vector_2k.messages_of). Needs the embedder (GPU when free), no database, no model call.

    vector_fixed.py --history A                          FINAL's asks: local-read-A -> local-read-v30k-A
    vector_fixed.py --history A --source local-read-4p-A the four points -> local-read-v30k-4p-A
"""
import argparse
import collections
import functools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

RUN = ROOT / "logs/final-run-main"
BUDGET = 30_000
CONDITION = "bare_dated_b30000"
MIN_OVERLAP = 0.95


def overlap(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else 1.0


def build(history, source=None, budget=BUDGET, controls=False):
    """*controls* (maintainer 2026-12-08): the no-memory controls and everyday asks instead of the questions, into
    local-read-v30k-ctl-<...>; the stamps still checked against ICE's prompts of the questions."""
    from experiments.final.dated_baselines import Stamped, stamps
    from experiments.final.vector_2k import messages_of
    from experiments.v3_repair.bare_vector import Index, chunk_turns, select
    from experiments.z2 import clock
    from experiments.z2 import read_passes as R
    from experiments.z2.ledger import load_history
    from src.memory import tokens
    from src.memory.embedder import get_embedder
    count = functools.lru_cache(maxsize=200_000)(tokens.count)
    source = source or f"local-read-{history}"
    src = RUN / source
    out = RUN / source.replace("local-read-", "local-read-v30k-ctl-" if controls else "local-read-v30k-", 1)
    keep = ("control", "everyday") if controls else ("question",)
    originals = load_history(history)
    units = lambda cond, kinds=keep: [u for u in (json.loads(p.read_text()) for p in sorted((src / "units" / cond).glob("*.json")))
                                      if u["ask"].get("kind", "question") in kinds]
    stamp = stamps(clock.table(history, originals)["turn_times"],
                   ("\n".join(m["content"] for m in u["stage"]["prompt_messages"]) for u in units("full_default", ("question",))))
    recents = {u["ask"]["id"]: u for u in units("recent_only")}
    embedder = get_embedder()
    index = Index(lambda texts: R.encode_backing_off(embedder, texts))
    agree, tallies, worst = [], [], []
    for u in units("bare_vector"):
        ask, saved = u["ask"], u["stage"]
        recent = recents[ask["id"]]["stage"]
        if messages_of(recent, saved["selected"], ask["question"]) != saved["prompt_messages"]:
            raise SystemExit(f"{ask['id']}: FINAL's vector prompt not rebuilt from its saved pieces")
        recent_from = u["checkpoint"] - sum(1 for m in recent["prompt_messages"][:-1] if m["role"] == "assistant") + 1
        plain = chunk_turns([r for r in originals if r["turn_number"] < recent_from], None)
        again = select(index, ask["question"], plain, saved["retrieval_budget"], None, count)
        o = overlap(((c.turn, c.role) for c, _ in again), ((p["turn"], p["role"]) for p in saved["selected"]))
        agree.append(o)
        worst.append((round(o, 3), ask["id"]))
        dated = [Stamped(c.turn, c.role, c.start, c.end, c.text, stamp[c.turn]) for c in plain]
        chosen = select(index, ask["question"], dated, budget, None, count)
        stage = dict(prompt_messages=R.bare_messages(recent, chosen, ask["question"]), retrieval_budget=budget,
                     selected=[dict(turn=c.turn, role=c.role, score=sc, tokens=count(c.render()), source_turns=[c.turn],
                                    text=c.render()) for c, sc in chosen],
                     selected_tokens=sum(count(c.render()) for c, _ in chosen))
        stage["prompt_tokens"] = sum(count(m["content"]) for m in stage["prompt_messages"])
        R.write_unit(R.unit_path(out, CONDITION, ask["id"]), dict(
            policy=R.POLICY, history=history, condition=CONDITION, ask=ask, checkpoint=u["checkpoint"],
            question_time=u["question_time"], decay_overlay="none", stage=stage))
        tallies.append((stage["selected_tokens"], stage["prompt_tokens"]))
    mean = sum(agree) / len(agree) if agree else 1.0
    report = dict(history=history, source=source, condition=CONDITION, budget=budget, questions=len(tallies),
                  ranking_agreement_with_final=round(mean, 4), lowest=sorted(worst)[:5],
                  mean_selected_tokens=round(sum(a for a, _ in tallies) / max(1, len(tallies))),
                  mean_prompt_tokens=round(sum(b for _, b in tallies) / max(1, len(tallies))))
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    if mean < MIN_OVERLAP:
        raise SystemExit(f"{history}: the fresh ranking agrees with FINAL's on {mean:.3f} of pieces (< {MIN_OVERLAP})")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--history", required=True)
    parser.add_argument("--source", help="read folder under logs/final-run-main (default local-read-<history>)")
    parser.add_argument("--controls", action="store_true",
                        help="the control and everyday asks -> local-read-v30k-ctl-<...>")
    args = parser.parse_args()
    print(json.dumps(build(args.history, args.source, controls=args.controls)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
