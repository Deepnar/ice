"""One question of a synthetic history followed through ICE's read path, from the prompt FINAL saved (S4, "Which poet do I admire most?",
turn 1175; the answer is in turn 158). Counts and ranks only. No model call.

    uv run --no-sync python experiments/final/trace_example.py
writes experiments/final/results/TRACE_EXAMPLE.json
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UNIT = ROOT / "logs/final-run-main/local-read-S4/units/full_default/a17cad594fa507c414b20279.json"
WORD = "Adrienne Vos"                                                # the answer, in the exchange of turn 158 and in the fact written from it
LEGS = {"facts": "codex_facts", "keywords": "bm25", "meaning": "vector", "archive": "cold"}


def main():
    unit = json.loads(UNIT.read_text())
    stage, gate = unit["stage"], unit["stage"]["gate"]
    rank = lambda pieces: next((i for i, p in enumerate(pieces, 1) if WORD in p["text"]), None)
    blocks = stage["context_ledger"]["blocks"]
    top = stage["ranked_candidates"][0]
    out = dict(question=unit["ask"]["question"], asked_at=unit["checkpoint"], classifier_p=gate["classifier_p_ltm"], rule_p=gate["b2_p_need_mem"],
               history_tokens=gate["b2_breakdown"]["total_tokens"], legs={k: dict(returned=len(stage["generated_by_leg"][v]), rank=rank(stage["generated_by_leg"][v])) for k, v in LEGS.items()},
               reranked=len(stage["ranked_candidates"]), rank_after=rank(stage["ranked_candidates"]), top_leg=top["leg"], top_score=top["score"], selected=len(stage["selected"]),
               memory_budget=stage["retrieval_budget"], memory_tokens=blocks["evidence"], recent_tokens=blocks["recent_turns"], prompt_tokens=stage["prompt_tokens"])
    (ROOT / "experiments/final/results/TRACE_EXAMPLE.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
