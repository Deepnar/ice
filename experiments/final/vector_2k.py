"""Plain vector search at a 2,000-token memory budget on the LSREP histories (maintainer 2026-12-02; post-FINAL,
exploratory; pre-registration revision 29) — the comparison ICE's 2K budget needs: the same cap for both.

FINAL saved plain vector search's ranked pieces (score order, text, token counts) for every question, packed to
ICE's own budget. This cuts that SAME ranking at 2,000 tokens by the same greedy rule (bare_vector.select: in
score order, a piece that no longer fits is passed over), in FINAL's prompt (read_passes.bare_messages over the
saved recent-turns prompt) — condition `bare_b2000`, read_passes' own name (Z2 D11b). No model, no GPU, no
database: re-embedding moved scores by up to 0.004 between runs and swapped near-ties (2026-12-02, LAP), so the
ranking FINAL's answers were given is the one kept. Only pieces FINAL packed can appear; the rest rank after
~17,000 tokens of better ones, so at 2,000 they could only have filled a few left-over tokens.

Proof on every question, before its unit is written: rebuilding FINAL's own prompt from the saved pieces must
give FINAL's saved prompt byte for byte, and the saved scores must be in descending order.

    vector_2k.py --history S1                   # units into logs/final-run-main/local-read-2kvec-<history>
"""
import argparse
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

RUN = ROOT / "logs/final-run-main"
BUDGET = 2_000
CONDITION = "bare_b2000"


def cut(pieces, budget):
    """bare_vector.select's packing over an already-ranked list: skip what does not fit, keep going."""
    chosen, used = [], 0
    for p in pieces:
        if used + p["tokens"] > budget:
            continue
        chosen.append(p)
        used += p["tokens"]
    return chosen


def messages_of(recent_stage, pieces, question):
    from experiments.z2.read_passes import bare_messages
    return bare_messages(recent_stage, [(SimpleNamespace(render=lambda t=p["text"]: t), None) for p in pieces], question)


def build(history):
    from experiments.z2 import read_passes as R
    from src.memory import tokens
    src, out = RUN / f"local-read-{history}", RUN / f"local-read-2kvec-{history}"
    finals = [json.loads(p.read_text()) for p in sorted((src / "units" / "bare_vector").glob("*.json"))]
    finals = [u for u in finals if u["ask"].get("kind", "question") == "question"]
    memory = prompt = 0
    for u in finals:
        ask, stage = u["ask"], u["stage"]
        recent = json.loads(R.unit_path(src, "recent_only", ask["id"]).read_text())["stage"]
        scores = [p["score"] for p in stage["selected"]]
        if scores != sorted(scores, reverse=True):
            raise SystemExit(f"{ask['id']}: FINAL's saved pieces are not in score order")
        if messages_of(recent, stage["selected"], ask["question"]) != stage["prompt_messages"]:
            raise SystemExit(f"{ask['id']}: FINAL's vector prompt not rebuilt from its saved pieces")
        chosen = cut(stage["selected"], BUDGET)
        messages = messages_of(recent, chosen, ask["question"])
        n_mem, n_prompt = sum(p["tokens"] for p in chosen), sum(tokens.count(m["content"]) for m in messages)
        R.write_unit(R.unit_path(out, CONDITION, ask["id"]), dict(
            policy=R.POLICY, history=history, condition=CONDITION, ask=ask, checkpoint=u["checkpoint"],
            question_time=u["question_time"], decay_overlay="none",
            stage=dict(prompt_messages=messages, retrieval_budget=BUDGET, prompt_tokens=n_prompt,
                       selected=chosen, selected_tokens=n_mem)))
        memory, prompt = memory + n_mem, prompt + n_prompt
    n = len(finals)
    report = dict(history=history, questions=n, rebuilt_final_prompts=n, budget=BUDGET,
                  mean_memory_tokens=round(memory / n), mean_prompt_tokens=round(prompt / n))
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--history", required=True)
    print(json.dumps(build(parser.parse_args().history)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
