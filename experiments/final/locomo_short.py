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


# Mem0's memory-system prompt for a single memory block (evaluation/prompts.py ANSWER_PROMPT_ZEP @ aae5989,
# Apache-2.0), verbatim in mem0_answer_prompt_zep.txt and pinned here; sent as ONE system message at
# temperature 0, the raw reply scored (evaluation/src/zep/search.py answer_question). The prompt Mem0's
# published Table 1 gave its memory systems (Zep; Mem0/LangMem got the two-speaker ANSWER_PROMPT): it
# converts relative dates and asks for under 5-6 words. Revision 23, second run (maintainer 2026-12-02).
ZEP_FILE = Path(__file__).with_name("mem0_answer_prompt_zep.txt")
ZEP_SHA256 = "95b8170c30bb86f0e6819cd4846e6e3cd24c9a82030f90dbe36c880b522b92fc"
VARIANTS = ("rag", "zep", "zep4omini", "zep41mini")   # zep4omini / zep41mini: the zep prompts, answered by
REANSWERS_ZEP = ("zep4omini", "zep41mini")             # GPT-4o-mini / GPT-4.1-mini (revisions 23, 27)
SHARDS = 8                                            # cache sessions per conversation (see build)


def zep_prompt():
    text = ZEP_FILE.read_text()
    if hashlib.sha256(text.encode()).hexdigest() != ZEP_SHA256:
        raise SystemExit(f"{ZEP_FILE} is not the pinned Mem0 prompt")
    return text


def zep_messages(question, context):
    """Jinja's render(memories=..., question=...) of a template with no other syntax == plain replacement."""
    return [{"role": "system", "content": zep_prompt().replace("{{memories}}", context).replace("{{question}}", question)}]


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


def short_dir(sid, variant="rag"):
    prompts = "zep" if variant in REANSWERS_ZEP else variant   # re-answers of the zep prompts, as built
    return RUN / (f"short-read-LOCOMO-{sid}" if prompts == "rag" else f"short-read-LOCOMO-{prompts}-{sid}")


def answers_dir(sid, variant="rag"):
    return RUN / (f"cloud-answers-LOCOMO-short-{sid}" if variant == "rag" else f"cloud-answers-LOCOMO-{variant}-{sid}")


def grade_dir(sid, variant="rag"):
    return RUN / (f"short-grade-LOCOMO-{sid}" if variant == "rag" else f"short-grade-LOCOMO-{variant}-{sid}")


def _without_session(unit):
    """A unit with its provider cache-session label removed — the label never changes the prompt."""
    return {**unit, "stage": {k: v for k, v in unit["stage"].items() if k != "cache_session"}}


def build(sid, variant="rag"):
    """(zep4omini / zep41mini build nothing new: they reuse the zep prompts, so every answerer sees the same bytes.)
    Writes one short-answer unit per saved ICE read (question asks only), same file name and ask, the
    prompt replaced. Returns counts. Refuses to overwrite a unit whose content would differ."""
    if variant in REANSWERS_ZEP:
        variant = "zep"
    src, dst = read_dir(sid), short_dir(sid, variant)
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
                       variant=variant,
                       stage=dict(prompt_messages=(short_messages if variant == "rag" else zep_messages)(
                                      unit["ask"]["question"], context),
                                  context_chars=len(context)))
            if variant == "zep":
                # SHARDS provider cache sessions per conversation, not one: answers.py runs a session's
                # prompts in order on ONE worker (2026-12-02: one session per conversation made the run
                # serial, ~5 s per answer); with SHARDS sessions the workers stay busy and each session
                # still finds the fixed instruction prefix cached after its first call.
                n_unit = counts[cond]["units"]
                new["stage"]["cache_session"] = f"locomo-zep-{sid}-{n_unit % SHARDS}"
            out = dst / "units" / cond / path.name
            text = json.dumps(new, indent=1, ensure_ascii=False) + "\n"
            if out.exists():
                if out.read_text() != text:
                    have = json.loads(out.read_text())
                    if variant == "zep" and _without_session(have) == _without_session(new):
                        out.write_text(text)          # only the cache-session label changed (resharding)
                    else:
                        raise SystemExit(f"{out} exists with different content — not overwritten")
            else:
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(text)
            counts[cond]["units"] += 1
            counts[cond]["empty_context"] += not context
    (dst / "build.json").write_text(json.dumps(dict(policy=POLICY, sid=sid, variant=variant, counts=counts), indent=1) + "\n")
    return counts


DRY = RUN / "short-read-LOCOMO-zep4omini-dry"


def build_dry(n_per_category=3):
    """The paid dry run's prompts: a few full-budget zep units of conv-26 per LoCoMo category (10 at most),
    copied unchanged from the zep prompts, so the dry run answers exactly what the full run will."""
    occ = {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o
           for o in json.loads((ROOT / "logs/final-locomo/conv-26/occurrences.json").read_text())}
    picked, per = [], {}
    for path in sorted((short_dir("conv-26", "zep") / "units" / "full_default").glob("*.json")):
        unit = json.loads(path.read_text())
        cat = (occ.get(unit["ask"]["id"]) or {}).get("type")
        if cat and per.get(cat, 0) < n_per_category and len(picked) < 10:
            per[cat] = per.get(cat, 0) + 1
            picked.append(path)
    out = DRY / "units" / "full_default"
    out.mkdir(parents=True, exist_ok=True)
    for path in picked:
        target = out / path.name
        if not target.exists():
            target.write_bytes(path.read_bytes())
    (DRY / "build.json").write_text(json.dumps(dict(policy=POLICY, units=len(picked), per_category=per), indent=1) + "\n")
    return dict(units=len(picked), per_category=per)


def score(sid, variant="rag"):
    """F1 and BLEU-1 (Mem0's code, experiments/locomo/grade.py) of every complete answer, per condition;
    no judge. Writes short-grade-LOCOMO-<id>/short-grades.jsonl and report.json."""
    from experiments.locomo.grade import bleu1, contexts, f1, load_nltk
    occ = {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o
           for o in json.loads((ROOT / f"logs/final-locomo/{sid}/occurrences.json").read_text())}
    load_nltk()
    rows = []
    for unit, answer in contexts(short_dir(sid, variant), answers_dir(sid, variant)):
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
    out = grade_dir(sid, variant)
    out.mkdir(parents=True, exist_ok=True)
    (out / "short-grades.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    report = {}
    for cond in CONDITIONS:
        g = [r for r in rows if r["condition"] == cond and r["status"] == "graded"]
        report[cond] = dict(graded=len(g), ungraded=sum(1 for r in rows if r["condition"] == cond and r["status"] != "graded"),
                            f1=round(statistics.fmean(r["f1"] for r in g), 4) if g else None,
                            bleu1=round(statistics.fmean(r["bleu1"] for r in g), 4) if g else None,
                            median_words=statistics.median(r["words"] for r in g) if g else None)
    (out / "report.json").write_text(json.dumps(dict(policy=POLICY, sid=sid, variant=variant, by_condition=report), indent=1) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("action", choices=("build", "score", "build-dry"))
    parser.add_argument("--sid", default="conv-26", help="a LoCoMo conversation id, e.g. conv-26")
    parser.add_argument("--variant", choices=VARIANTS, default="rag",
                        help="rag: Mem0's plain-retrieval prompt; zep: its memory-system prompt (single memory block)")
    args = parser.parse_args()
    if args.action == "build-dry":
        print(json.dumps(build_dry(), indent=1))
        return 0
    print(json.dumps(build(args.sid, args.variant) if args.action == "build" else score(args.sid, args.variant), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
