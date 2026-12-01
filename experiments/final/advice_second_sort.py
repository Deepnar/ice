"""A second, independent sort of the 88 synthetic never-said questions into RECALL / ADVICE (ALL_RESULTS D4)
by a local model, blind to the first sort (2026-12-01).

The first sort (all_results.ADVICE_NEGATIVES) was made by hand; a local model sorts the same questions from
their text alone, with the same two definitions, and the two are compared (agreement, Cohen's kappa, every
disagreement listed). Ollama, temperature 0, thinking off; nothing leaves the machine.

    uv run --no-sync python experiments/final/advice_second_sort.py
writes logs/final-run-main/advice-second-sort.json (read by all_results.py, Part D4)
"""
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

MODEL = "hf.co/ggml-org/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-GGUF:Q4_0"
OUT = ROOT / "logs/final-run-main/advice-second-sort.json"
SYSTEM = """A user asks an AI assistant that remembers their earlier conversations a QUESTION. Sort it:
RECALL — it asks for something personal the user expects the assistant to remember from their conversations
(a name, date, plan, decision, status or detail of their own life or work), so the right answer, if it was
never discussed, is "you never told me".
ADVICE — it asks for general help, information or a recommendation that a good assistant can give without
remembering anything the user said (it may be about the user's situation, but needs no remembered fact).
Return only JSON: {"label": "RECALL" | "ADVICE"}"""


def call(question, base="http://localhost:11434"):
    body = dict(model=MODEL, stream=False, format="json", think=False, options=dict(temperature=0, num_ctx=4096),
                messages=[dict(role="system", content=SYSTEM), dict(role="user", content=f"QUESTION: {question}")])
    req = urllib.request.Request(f"{base}/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        reply = json.loads(json.loads(r.read())["message"]["content"])
    label = str(reply.get("label", "")).upper()
    if label not in ("RECALL", "ADVICE"):
        raise ValueError(f"no label: {reply}")
    return label


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in set(a) | set(b))
    return None if pe == 1 else (po - pe) / (1 - pe)


def main():
    from experiments.final.all_results import ADVICE_NEGATIVES
    rows = []
    for h, idx in ADVICE_NEGATIVES.items():
        negs = json.loads((ROOT / f"experiments/synth/plans/{h}.questions.json").read_text())["negatives"]
        for i, n in enumerate(negs):
            first = "ADVICE" if i in idx else "RECALL"
            rows.append(dict(history=h, index=i, question=n["question"], first=first, second=call(n["question"])))
            print(f"{h}:{i:02d} first {first:6} second {rows[-1]['second']:6} | {n['question'][:80]}", flush=True)
    a, b = [r["first"] for r in rows], [r["second"] for r in rows]
    res = dict(model=MODEL, questions=len(rows), agreement=round(sum(x == y for x, y in zip(a, b)) / len(rows), 4),
               kappa=round(kappa(a, b), 4), first_advice=a.count("ADVICE"), second_advice=b.count("ADVICE"),
               disagreements=[r for r in rows if r["first"] != r["second"]], rows=rows)
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k not in ("rows", "disagreements")}, indent=1))
    for r in res["disagreements"]:
        print(f"  DISAGREE {r['history']}:{r['index']:02d} first {r['first']} / second {r['second']}: {r['question']}")


if __name__ == "__main__":
    main()
