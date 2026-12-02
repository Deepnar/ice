"""ICE on LoCoMo with Mem0's short-answer protocol — an external reference point for F1 / BLEU-1
(maintainer, 2026-12-02; post-FINAL, ICE only; pre-registration revision 23).

FINAL answered LoCoMo with LSREP's answer prompt (one prompt for every condition), so answers run a
median of ~286 words against LoCoMo's ~3-word key, and the word-overlap scores F1 / BLEU-1 come out near
zero. Mem0's evaluation — the most reproduced LoCoMo protocol — asks the answerer for the shortest
possible answer. This re-answers ICE's SAVED retrievals (nothing re-retrieved, no replay, no GPU) with
Mem0's plain-retrieval prompt, verbatim, and scores F1 / BLEU-1 with Mem0's code (no judge):

    mem0ai/mem0 evaluation/src/rag.py @ aae5989 (Apache-2.0): system message + PROMPT below, temperature 0,
    the whole reply scored (response.choices[0].message.content.strip()).

The context is ICE's retrieved memory exactly as FINAL gave it to the answerer — the evidence block of
the saved prompt (after "=== RETRIEVED CONTEXT ==="), which is what Mem0's protocol hands the answerer for
every system it evaluates (memories / retrieved chunks; no recent turns, no system prompt of ICE's).
Conditions: ICE as it runs (full_default) and ICE at a 2K memory budget (full_b2000). Categories 1-4
(question asks only; the controls are not answered).

Safety: writes ONLY new folders — logs/final-run-main/short-read-LOCOMO-<id> (units) and
short-grade-LOCOMO-<id> (scores); the answers go to cloud-answers-LOCOMO-short-<id> via answers.py. FINAL's
local-read-* / cloud-answers-* / grade-* folders are only read. A unit already written is compared and
never overwritten with different content.

    uv run --no-sync python experiments/final/locomo_short.py build --sid conv-26
    uv run --no-sync python experiments/final/locomo_short.py score --sid conv-26
"""
import argparse
import hashlib
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

POLICY = "ice-final-locomo-short-1"
RUN = ROOT / "logs/final-run-main"
CONDITIONS = ("full_default", "full_b2000")
CONTEXT_HEADER = "=== RETRIEVED CONTEXT ==="          # experiments/z2/read_passes.py CONTEXT_HEADER

# Mem0's plain-retrieval baseline, verbatim (evaluation/src/rag.py @ aae5989). The system message is the
# concatenation of its string pieces exactly as Python joins them (no spaces added between pieces).
SYSTEM = ("You are a helpful assistant that can answer "
          "questions based on the provided context."
          "If the question involves timing, use the conversation date for reference."
          "Provide the shortest possible answer."
          "Use words directly from the conversation when possible."
          "Avoid using subjects in your answer.")
PROMPT = "\n# Question: \n{QUESTION}\n\n# Context: \n{CONTEXT}\n\n# Short answer:\n"   # trailing spaces as in rag.py


def evidence(messages):
    """ICE's retrieved memory as given to the answerer: the evidence message's text after the header;
    '' when the read retrieved nothing (no evidence pair in the prompt)."""
    for m in messages:
        if m["role"] == "user" and m["content"].startswith(CONTEXT_HEADER):
            return m["content"][len(CONTEXT_HEADER):].lstrip("\n")
    return ""


def short_messages(question, context):
    """Mem0's rag.py request: its system message, then its PROMPT rendered (Jinja's {{X}} -> the value)."""
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": PROMPT.format(QUESTION=question, CONTEXT=context)}]


def read_dir(sid):
    return RUN / f"local-read-LOCOMO-{sid}"


def short_dir(sid):
    return RUN / f"short-read-LOCOMO-{sid}"


def answers_dir(sid):
    return RUN / f"cloud-answers-LOCOMO-short-{sid}"


def grade_dir(sid):
    return RUN / f"short-grade-LOCOMO-{sid}"


def build(sid):
    """Writes one short-answer unit per saved ICE read (question asks only), same file name and ask, the
    prompt replaced. Returns counts. Refuses to overwrite a unit whose content would differ."""
    src, dst = read_dir(sid), short_dir(sid)
    if not src.exists():
        raise SystemExit(f"{src} missing — FINAL's LoCoMo read is the input")
    counts = {c: dict(units=0, empty_context=0) for c in CONDITIONS}
    for cond in CONDITIONS:
        for path in sorted((src / "units" / cond).glob("*.json")):
            unit = json.loads(path.read_text())
            if unit["ask"].get("kind", "question") != "question":
                continue
            context = evidence(unit["stage"]["prompt_messages"])
            new = dict(ask=unit["ask"], condition=unit["condition"], checkpoint=unit.get("checkpoint"),
                       history=unit.get("history"), question_time=unit.get("question_time"), policy=POLICY,
                       source_unit=str(path.relative_to(ROOT)),
                       source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                       stage=dict(prompt_messages=short_messages(unit["ask"]["question"], context),
                                  context_chars=len(context)))
            out = dst / "units" / cond / path.name
            text = json.dumps(new, indent=1, ensure_ascii=False) + "\n"
            if out.exists():
                if out.read_text() != text:
                    raise SystemExit(f"{out} exists with different content — not overwritten")
            else:
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(text)
            counts[cond]["units"] += 1
            counts[cond]["empty_context"] += not context
    (dst / "build.json").write_text(json.dumps(dict(policy=POLICY, sid=sid, counts=counts), indent=1) + "\n")
    return counts


def score(sid):
    """F1 and BLEU-1 (Mem0's code, experiments/locomo/grade.py) of every complete answer, per condition;
    no judge. Writes short-grade-LOCOMO-<id>/short-grades.jsonl and report.json."""
    from experiments.locomo.grade import bleu1, contexts, f1, load_nltk
    occ = {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o
           for o in json.loads((ROOT / f"logs/final-locomo/{sid}/occurrences.json").read_text())}
    load_nltk()
    rows = []
    for unit, answer in contexts(short_dir(sid), answers_dir(sid)):
        o = occ.get(unit["ask"]["id"])
        if o is None or o.get("category") not in (1, 2, 3, 4):
            continue
        key = f"{unit['condition']}|{unit['ask']['id']}"
        if answer.get("finish") != "complete":
            rows.append(dict(key=key, condition=unit["condition"], category=o["type"], status="ungraded",
                             reason=answer.get("finish")))
            continue
        gold = str(o["reference"]["answer"])
        rows.append(dict(key=key, condition=unit["condition"], category=o["type"], status="graded",
                         f1=round(f1(answer["text"], gold), 4), bleu1=round(bleu1(answer["text"], gold), 4),
                         words=len(answer["text"].split())))
    out = grade_dir(sid)
    out.mkdir(parents=True, exist_ok=True)
    (out / "short-grades.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    report = {}
    for cond in CONDITIONS:
        g = [r for r in rows if r["condition"] == cond and r["status"] == "graded"]
        report[cond] = dict(graded=len(g), ungraded=sum(1 for r in rows if r["condition"] == cond and r["status"] != "graded"),
                            f1=round(statistics.fmean(r["f1"] for r in g), 4) if g else None,
                            bleu1=round(statistics.fmean(r["bleu1"] for r in g), 4) if g else None,
                            median_words=statistics.median(r["words"] for r in g) if g else None)
    (out / "report.json").write_text(json.dumps(dict(policy=POLICY, sid=sid, by_condition=report), indent=1) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("action", choices=("build", "score"))
    parser.add_argument("--sid", required=True, help="a LoCoMo conversation id, e.g. conv-26")
    args = parser.parse_args()
    print(json.dumps(build(args.sid) if args.action == "build" else score(args.sid), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
