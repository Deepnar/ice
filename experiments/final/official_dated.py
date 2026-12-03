"""The vector baselines on the public benchmarks under the official protocols, with and without dates (maintainer 2026-12-03;
post-FINAL, exploratory; pre-registration revision 35). Same readers, prompts and judges as ICE's official rows (revisions 23, 26):
only whose memory is in the prompt changes. Free OpenAI allowance only.

  LongMemEval-S, 100 questions: LongMemEval's reader prompt, GPT-4o-mini, official GPT-4o judge
      bare_dated, bare_dated_b2000, bare_vector, bare_b2000   (the full-budget and 2,000-token vector prompts' memory)
  LoCoMo, 1,540 questions: Mem0's memory-system prompt, GPT-4o-mini answering and judging (J)
      bare_dated_b2000, bare_b2000                             (2,000 tokens; at full budget the vector baseline is shown the
                                                               whole conversation, published at 72.3-72.9 J)

    official_dated.py build | judge-lme | judge-locomo bare_dated_b2000 | judge-locomo bare_b2000 | tokens
"""
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import official_judges as O  # noqa: E402  (also puts experiments/lme on the path)

RUN = O.RUN
LME_CONDITIONS = {"bare_dated": RUN / "lme-dated", "bare_dated_b2000": RUN / "lme-dated", "bare_b2000": RUN / "lme-dated",
                  "bare_vector": RUN / "local-lmes"}
LOCOMO_CONDITIONS = ("bare_dated_b2000", "bare_b2000")
OUT_LME, OUT_LOCOMO = RUN / "official-dated-lme", (lambda sid: RUN / f"official-dated-LOCOMO-{sid}")


def write(path, unit):
    """One unit, never overwriting a different one."""
    text = json.dumps(unit, indent=1, ensure_ascii=False) + "\n"
    if path.exists() and path.read_text() != text:
        raise SystemExit(f"{path} exists with different content — not overwritten")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def questions(folder, condition):
    for path in sorted((folder / "units" / condition).glob("*.json")):
        unit = json.loads(path.read_text())
        if unit["ask"].get("kind", "question") == "question":
            yield path, unit


def build():
    counts = defaultdict(int)
    for condition, folder in LME_CONDITIONS.items():
        for path, unit in questions(folder, condition):
            new = O._unit(unit["ask"], condition, O.evidence(unit["stage"]["prompt_messages"]), path)
            write(OUT_LME / "units" / condition / path.name, new)
            counts[condition + " LME"] += 1
    from experiments.final import locomo_short as LS
    for sid in O.LOCOMO_SIDS:
        for condition in LOCOMO_CONDITIONS:
            for path, unit in questions(RUN / f"local-read-dated-LOCOMO-{sid}", condition):
                context = LS.evidence(unit["stage"]["prompt_messages"])
                write(OUT_LOCOMO(sid) / "units" / condition / path.name, dict(
                    ask=unit["ask"], condition=condition, checkpoint=unit.get("checkpoint"), history=unit.get("history"),
                    question_time=unit.get("question_time"), policy=O.POLICY, source_unit=str(path.relative_to(ROOT)),
                    source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), variant="zep",
                    stage=dict(prompt_messages=LS.zep_messages(unit["ask"]["question"], context), context_chars=len(context))))
                counts[condition + " LoCoMo"] += 1
    for folder in (OUT_LME, *map(OUT_LOCOMO, O.LOCOMO_SIDS)):
        (folder / "build.json").write_text(json.dumps(dict(policy=O.POLICY, units=sum(1 for _ in (folder / "units").glob("*/*.json")))) + "\n")
    return dict(counts)


def judge_lme():
    """The official GPT-4o judge over the LongMemEval answers (same prompt and settings as revision 26)."""
    from experiments.lme.score import get_anscheck_prompt
    from experiments.locomo.grade import contexts
    from experiments.z2.profiles import generator
    out = RUN / "official-dated-judge-lme"
    store = out / "judge.jsonl"
    done = O._durable(store)
    jobs = [(f"{u['condition']}|{u['ask']['id']}", u, a["text"]) for u, a in contexts(OUT_LME, RUN / "cloud-official-dated-lme")
            if a.get("finish") == "complete" and f"{u['condition']}|{u['ask']['id']}" not in done]
    if jobs:
        judge = generator("gpt4o-judge")

        def one(job):
            key, unit, hyp = job
            ask = unit["ask"]
            prompt = get_anscheck_prompt(ask["type"], ask["question"], ask["answer"], hyp, abstention=bool(ask.get("abstention")))
            result = judge.generate([{"role": "user", "content": prompt}], temperature=0, max_output_tokens=10)
            return dict(key=key, condition=unit["condition"], question=ask["id"], type=ask["type"], abstention=bool(ask.get("abstention")),
                        correct="yes" in result.text.lower(), reply=result.text, **O._usage(result))
        O._run_jobs(jobs, store, one)
    rows = list(O._durable(store).values())
    by = defaultdict(list)
    for r in rows:
        by[r["condition"]].append(r)
    report = dict(policy=O.POLICY, judged=len(rows), conditions={c: O._accuracy(v) for c, v in by.items()})
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


def judge_locomo(condition):
    """Mem0's J prompt with GPT-4o-mini over one condition's LoCoMo answers (same as revision 26's)."""
    from experiments.locomo.grade import J_PROMPT, contexts, label
    from experiments.z2.profiles import generator
    import statistics
    out = RUN / f"official-dated-judge-locomo-{condition}"
    store = out / "j.jsonl"
    done, jobs = O._durable(store), []
    for sid in O.LOCOMO_SIDS:
        occ = {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o
               for o in json.loads((ROOT / f"logs/final-locomo/{sid}/occurrences.json").read_text())}
        for unit, answer in contexts(OUT_LOCOMO(sid), RUN / f"cloud-official-dated-LOCOMO-{condition}-{sid}"):
            if unit["condition"] != condition:
                continue
            o, key = occ[unit["ask"]["id"]], f"{sid}|{unit['condition']}|{unit['ask']['id']}"
            if o["category"] in (1, 2, 3, 4) and answer.get("finish") == "complete" and key not in done:
                jobs.append((key, unit["condition"], o, answer["text"]))
    if jobs:
        judge = generator("gpt4omini-json")

        def one(job):
            key, cond, o, text = job
            prompt = J_PROMPT.format(question=o["question"], gold_answer=str(o["reference"]["answer"]), generated_answer=text)
            result = judge.generate([{"role": "user", "content": prompt}], temperature=0, max_output_tokens=300)
            return dict(key=key, condition=cond, category=o["category"], j=label(result.text), reply=result.text, **O._usage(result))
        O._run_jobs(jobs, store, one)
    rows = [r for r in O._durable(store).values() if r["j"] is not None]
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[r["condition"]][r["category"]].append(r["j"])
        by[r["condition"]]["all"].append(r["j"])
    report = dict(policy=O.POLICY, judged=len(rows), conditions={
        c: {str(k): dict(n=len(v), j=round(statistics.fmean(v), 4)) for k, v in sorted(x.items(), key=str)} for c, x in by.items()})
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


def tokens():
    """What the run needs, counted with the GPT-4o family's tokenizer (prompts only; ~30 output tokens a LoCoMo answer)."""
    import tiktoken
    enc = tiktoken.get_encoding("o200k_base")
    n = lambda folder, c: (lambda v: dict(prompts=len(v), tokens=sum(v)))([sum(len(enc.encode(m["content"])) for m in
                                                                              u["stage"]["prompt_messages"]) for _, u in questions(folder, c)])
    lme = {c: n(OUT_LME, c) for c in LME_CONDITIONS}
    loc = {}
    for c in LOCOMO_CONDITIONS:
        parts = [n(OUT_LOCOMO(s), c) for s in O.LOCOMO_SIDS]
        loc[c] = dict(prompts=sum(p["prompts"] for p in parts), tokens=sum(p["tokens"] for p in parts))
    return dict(lme=lme, locomo=loc)


if __name__ == "__main__":
    actions = {"build": build, "judge-lme": judge_lme, "judge-locomo": lambda: judge_locomo(sys.argv[2]), "tokens": tokens}
    print(json.dumps(actions[sys.argv[1]](), indent=1))
