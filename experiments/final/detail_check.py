"""FAILED VALIDATION, NOT A RESULT (2026-12-20): on the maintainer's hand-labelled answers (ALL_RESULTS D2) it flagged 90 of 107
clean answers (84%; the claim checker 55%) and 5 of 6 with a real invention. The per-claim rule breaks on whole answers: backticks
pair across quotes, turn numbers and counts, dates from memory labels. Output kept in logs/final-run-main/detail-check-failed/.

Whole-answer detail check, no model (maintainer 2026-12-20; the added runs are graded right/wrong only, so no claim list exists).

Every answer to a question is searched for its checkable details by sca_recheck.py's own rule (quoted values, multi-word proper names,
numbers; `details`). Each detail is looked up twice:
  in the prompt   the text the reader was given (memory + the turns shown): a detail not there came from the reader itself
  in the chat     the whole conversation up to the question: a detail not there cannot have come from memory at all
Two rates per system: answers with at least one detail not in the prompt / not in the chat, and the share of details found.
Exploratory, like sca_recheck: it sees names, numbers and quotes only, and a general-knowledge detail ("new moon") counts as not found.
Human check of the same rule (ALL_RESULTS Part D2): it withdrew 22 stated claims and 1 real invention.

    uv run --no-sync python experiments/final/detail_check.py     writes experiments/final/results/DETAIL_CHECK.{json,md}
"""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final.sca_recheck import Conversation, details, norm  # noqa: E402

RUN = ROOT / "logs/final-run-main"
Z4 = os.path.relpath(ROOT / "logs/z4-run-main", RUN)
PEOPLE = ("STORY", "NOVEL", "VIDEO", "CIRCUIT", "STUDENT", "DEMAND")
OUT = ROOT / "logs/final-run-main/detail-check-failed/DETAIL_CHECK"
NAMES = {"full_default": "ICE", "bare_dated": "vector", "recent_only": "recent turns", "mem0": "Mem0", "amem": "A-Mem", "graphiti": "Graphiti"}


def sources(h):
    """(units folder, answers folder, conditions) for one person's five systems, and the parts at 2K."""
    yield RUN / f"local-read-real-{h}", RUN / f"dfr-answers-real-{h}", ("full_default", "bare_dated")
    for s in ("mem0", "amem", "graphiti"):
        yield RUN / Z4 / f"local-z4-wrap-{s}-{h}", RUN / f"dfr-answers-{s}-{h}", (s,)
    yield RUN / f"parts-2k-{h}", RUN / f"dfr-answers-parts2k-{h}", None


def rows(units, answers, conds):
    from experiments.z2.answers import prompt_sha
    if not (answers / "answers.jsonl").exists():
        return
    got = {}
    for line in (answers / "answers.jsonl").open():
        r = json.loads(line)
        if r.get("finish") == "complete":
            got[r["prompt_sha256"]] = r["text"]
    for d in sorted((units / "units").iterdir()) if (units / "units").exists() else ():
        if conds is not None and d.name not in conds:
            continue
        for p in d.glob("*.json"):
            u = json.loads(p.read_text())
            if u["ask"].get("kind") != "question":
                continue
            msgs = u["stage"]["prompt_messages"]
            text = got.get(prompt_sha(msgs))
            if text is not None:
                yield d.name, u, " ".join(norm(m.get("content")) for m in msgs), text


def main():
    tally = defaultdict(lambda: defaultdict(int))
    for h in PEOPLE:
        conv = Conversation(h)
        for units, answers, conds in sources(h):
            for cond, u, prompt, text in rows(units, answers, conds):
                found = details(text)
                chat = conv.upto(u["checkpoint"])
                t = tally[NAMES.get(cond, cond)]
                t["answers"] += 1
                t["details"] += len(found)
                not_prompt = [d for d in found if d not in prompt]
                not_chat = [d for d in found if d not in chat]
                t["details_not_in_prompt"] += len(not_prompt)
                t["details_not_in_chat"] += len(not_chat)
                t["answers_any_not_in_prompt"] += bool(not_prompt)
                t["answers_any_not_in_chat"] += bool(not_chat)
                t[f"answers_{h}"] += 1
    res = {k: dict(v) for k, v in tally.items()}
    OUT.with_suffix(".json").write_text(json.dumps(res, indent=1) + "\n")
    pc = lambda a, b: f"{100 * a / b:.1f}" if b else "—"
    md = ["# Whole-answer detail check (no model)", "", "Written by `experiments/final/detail_check.py`; do not edit by hand. Reader Qwen4 35B A3B "
          "(low thinking); questions only. Exploratory: names, numbers and quotes only; general knowledge counts as not found.", "",
          "| system | answers | details | % details not in its prompt | % details not in the chat | % answers with one not in the prompt "
          "| % answers with one not in the chat |", "|---|---|---|---|---|---|---|"]
    for k, t in sorted(res.items(), key=lambda kv: -kv[1]["answers"]):
        md.append(f"| {k} | {t['answers']} | {t['details']} | {pc(t['details_not_in_prompt'], t['details'])} | "
                  f"{pc(t['details_not_in_chat'], t['details'])} | {pc(t['answers_any_not_in_prompt'], t['answers'])} | "
                  f"{pc(t['answers_any_not_in_chat'], t['answers'])} |")
    OUT.with_suffix(".md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
