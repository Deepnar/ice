"""P20: what a second answering model from another family answered on this machine (Qwen3.6 35B-A3B, thinking off, over FINAL's saved
prompts of ICE and undated vector search). Counts only: the judge of record was withdrawn before these were graded. No model call. Writes results/LOCAL_SECOND.json; both papers
read their numbers from it.

    uv run --no-sync python experiments/final/local_second.py
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "logs" / "final-run-main"
OUT = ROOT / "experiments" / "final" / "results" / "LOCAL_SECOND.json"
HISTORIES = ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9", "A", "SW", "LAP", "ICE2", "B", "STORY", "NOVEL", "VIDEO", "CIRCUIT", "STUDENT", "DEMAND")
CONDITIONS = {"full_default": "ice", "bare_vector": "vector"}


def answered(history):
    folder = RUN / f"p20-answers-{history}"
    index = json.loads((folder / "index.json").read_text())["index"]
    last = {}
    for line in (folder / "answers.jsonl").read_text().splitlines():
        if line.strip():
            row = json.loads(line)
            last[row["prompt_sha256"]] = row["finish"]
    return Counter((CONDITIONS[key.split("|")[0]], last.get(sha, "missing")) for key, sha in index.items())


def main():
    by_history = {h: {f"{side}-{finish}": n for (side, finish), n in sorted(answered(h).items())} for h in HISTORIES}
    total = Counter()
    for row in by_history.values():
        total.update(row)
    out = dict(model="Qwen3.6 35B-A3B (UD-IQ4_XS), thinking off, temperature 0", prompts=sum(total.values()),
               complete=sum(n for k, n in total.items() if k.endswith("-complete")), totals=dict(total), histories=by_history)
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "histories"}, indent=1))


if __name__ == "__main__":
    main()
