"""Whether the classifier's labelled data holds any of the six people's text (2026-12-20; no model call; exploratory).

classifier_overlap.py counts the author's five histories, whose turns are in the training set. This counts the six people's
(public WildChat users): their user turns longer than 25 characters, and the questions and no-memory prompts written for
them, matched word for word (lowercased, punctuation folded) against every row of the labelled set, train, validation and
test. A match is reported with its length and the source of the matching row, never its text.

    uv run --no-sync python experiments/final/classifier_overlap_six.py
writes experiments/final/results/CLASSIFIER_SIX_OVERLAP.json (counts only)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.z2.ledger import load_history  # noqa: E402

SIX = ("STORY", "NOVEL", "VIDEO", "CIRCUIT", "STUDENT", "DEMAND")
DATA = ROOT / "data/labeled/v2"
RUN = ROOT / "logs/final-run-main"
OUT = ROOT / "experiments/final/results/CLASSIFIER_SIX_OVERLAP.json"
MIN_CHARS = 25                        # as classifier_overlap.py: a shorter turn ("ok", "continue") matches by chance

norm = lambda t: re.sub(r"\W+", " ", (t or "").lower()).strip()


def main():
    rows = [json.loads(line) for split in ("train", "val", "test") for line in (DATA / f"{split}.jsonl").open()]
    source = {}
    for r in rows:
        source.setdefault(norm(r["text"]), set()).add(r["source"])
    turns, questions = {}, set()
    for h in SIX:
        t = [x for x in (norm(y.get("prompt")) for y in load_history(h)) if len(x) > MIN_CHARS]
        turns[h] = dict(turns=len(t), in_labelled=sum(x in source for x in t))
        for f in (RUN / f"local-read-real-{h}" / "units" / "full_default").glob("*.json"):
            a = json.loads(f.read_text())["ask"]
            q = a.get("question") or a.get("prompt") or a.get("text")
            if q:
                questions.add(norm(q))
    matches = sorted((len(q.split()), sorted(source[q])) for q in questions if q in source)
    out = dict(labelled_rows=len(rows), turns=turns, turns_total=sum(v["turns"] for v in turns.values()),
               turns_in_labelled=sum(v["in_labelled"] for v in turns.values()), questions=len(questions),
               questions_in_labelled=len(matches), question_matches=[dict(words=w, sources=s) for w, s in matches])
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "turns"}))


if __name__ == "__main__":
    main()
