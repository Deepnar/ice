"""Official-protocol checks on public benchmarks (maintainer 2026-12-02; post-FINAL, ICE only; pre-registration
revision 26). OpenAI calls go through profiles' free-allowance guard: a call that would take the day's use of the
shared public-benchmark project past 98% of its free quota waits for the 00:00 UTC reset instead of paying.

LongMemEval-S, FINAL's 100-question stratified slice, ICE only, ONE official lane:
  * answer prompt: LongMemEval's own recommended reader, verbatim (src/generation/run_generation.py, reading
    method "con" = step by step over plain history chats; README "We recommend `con`"; commit d0c699f), one user
    message, gpt-4o-mini, temperature 0, max_tokens 800 (the script's gen_length for it). The history slot holds
    ICE's retrieved memory as ICE built it (its evidence block); the date slot the question's own date.
  * the official reader always sees history, so where ICE's last check withheld memory (FINAL: 8 of 100,
    `rescue_withheld` — retrieved, budgeted, then held back because the reranker's best score was under the
    bar), the question is read again from FINAL's kept store with that bar off (R10's designed override,
    oracle.RESCUE_CONDITION: memory_source_rescue_min_score -1000) — the SAME rule for every withheld question,
    never chosen per question. The same read without the override is taken beside it and must reproduce FINAL.
    Those questions are also answered with the empty history ICE gave ("as ICE decided"), reported beside.
  * optional 2K lane: every question read again at a fixed 2,000-token memory budget (the LSREP 2K preset), the
    same rule for withheld ones.
  * judge: the official one — gpt-4o-2024-08-06, get_anscheck_prompt verbatim (experiments/lme/score.py, from
    src/evaluation/evaluate_qa.py), user message, temperature 0, max_tokens 10, correct = "yes" in the reply.
LoCoMo: Mem0's J (evaluation/metrics/llm_judge.py @ aae5989) — ACCURACY_PROMPT verbatim (experiments/locomo/
grade.py J_PROMPT), gpt-4o-mini, user message, JSON mode, temperature 0 — over revision 23's GPT-4o-mini short
answers (cloud-answers-LOCOMO-zep4omini-*), categories 1–4. Nothing is re-answered.

    official_judges.py lme-reread --mode rescue|b2000        # GPU, FINAL's kept LME stores (restored, not replayed)
    official_judges.py lme-build [--dry N]                   # the official prompts, new folders
    (answers: experiments/z2/answers.py --answerer gpt4omini-lme, through the runner)
    official_judges.py lme-judge [--dry N]
    official_judges.py locomo-j [--dry N]
    official_judges.py tokens                                # the token count, before anything is sent
"""
import argparse
import hashlib
import json
import os
import statistics
import subprocess
import sys
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments/lme"))   # score.py imports its sibling cloud_provider by bare name

POLICY = "ice-final-official-judges-1"
RUN = ROOT / "logs/final-run-main"
LME_FINAL = RUN / "local-lmes"                       # FINAL's reads and kept stores (only read; stores restored)
REREAD = {"rescue": RUN / "lme-reread", "b2000": RUN / "lme-reread-2k"}
OFFICIAL = RUN / "lme-official"
LOCOMO_SIDS = ("conv-26", "conv-30", "conv-41", "conv-42", "conv-43", "conv-44", "conv-47", "conv-48", "conv-49",
               "conv-50")
CONTEXT_HEADER = "=== RETRIEVED CONTEXT ==="
# LongMemEval reader, reading method "con" (step by step), plain history — verbatim from run_generation.py.
LME_READER = ("I will give you several history chats between you and a user. Please answer the question based on "
              "the relevant chat history. Answer the question step by step: first extract all the relevant "
              "information, and then reason over the information to get the answer.\n\n\nHistory Chats:\n\n{}\n\n"
              "Current Date: {}\nQuestion: {}\nAnswer (step by step):")
JUDGE_WORKERS = max(1, min(32, int(os.environ.get("ICE_JUDGE_WORKERS", "4"))))   # calls side by side


def evidence(messages):
    for m in messages:
        if m["role"] == "user" and m["content"].startswith(CONTEXT_HEADER):
            return m["content"][len(CONTEXT_HEADER):].lstrip("\n")
    return ""


def lme_prompt(history, date, question):
    return LME_READER.format(history, date, question)


def withheld(stage):
    return not stage.get("selected")


def final_units():
    return {p.name: json.loads(p.read_text()) for p in sorted((LME_FINAL / "units" / "full").glob("*.json"))}


# ── the re-read (GPU; FINAL's kept stores) ──────────────────────────────────────────────────────────────────

def snapshot_database(qid):
    d = LME_FINAL / "instances" / qid / "seed.recovery"
    generation = json.loads((d / "current.json").read_text())["generation"]
    return json.loads((d / generation / "store.manifest.json").read_text())["database"]


def reread_conditions(mode):
    base = "full" if mode == "rescue" else "full_b2000"
    return base, base + "_rescue"


def reread(mode, qids=None):
    """Parent: each question in a child bound to the database its store was saved from (snapshot.restore
    refuses any other); one child per database, in turn. Resumable: a question whose units exist is skipped."""
    from sqlalchemy.engine import make_url
    from src.api.config import settings
    units = final_units()
    if qids is None:
        qids = [u["ask"]["id"] for u in units.values() if mode == "b2000" or withheld(u["stage"])]
    out = REREAD[mode]
    base, forced = reread_conditions(mode)
    from experiments.z2.read_passes import unit_path
    todo = defaultdict(list)
    for q in qids:
        if not (unit_path(out, base, q).exists() and unit_path(out, forced, q).exists()):
            todo[snapshot_database(q)].append(q)
    codes = []
    for database, qs in sorted(todo.items()):         # one at a time: the GPU is shared with the local answerer
        url = make_url(settings.database_url).set(database=database).render_as_string(hide_password=False)
        codes.append(subprocess.run(
            [sys.executable, __file__, "lme-reread-child", "--mode", mode, "--database", database, "--questions", *qs],
            cwd=ROOT, env=dict(os.environ, DATABASE_URL=url, ICE_TEST_DATABASE=database)).returncode)
    report = reread_report(mode, qids)
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    if any(codes):
        raise SystemExit(f"a re-read child failed: {codes}")
    return report


def reread_child(mode, database, qids):
    if os.environ.get("ICE_TEST_DATABASE") != database or database == "ice_db":
        raise SystemExit("re-read refused: not bound to its own scratch database")
    import uuid
    from experiments.z2 import oracle as O
    from experiments.z2 import read_passes as R
    from experiments.z2.read_passes import Reader
    from src.api.db import SessionLocal
    from src.memory.models import Conversation
    O.select_dataset("s")
    instances = {i["question_id"]: i for i in O.load_instances() if i["question_id"] in set(qids)}
    out = REREAD[mode]
    base, forced = reread_conditions(mode)
    budget = None if mode == "rescue" else 2000
    reader = Reader()
    for q in qids:
        started = time.time()
        inst = instances[q]
        plan = O.layout(inst)
        O.restore_final(LME_FINAL / "instances" / q)
        restored = time.time() - started
        ask, now = O.ask_of(inst), plan["question_time"]
        with SessionLocal() as db:
            conv = Conversation(id=uuid.uuid4(), memory_scope_type="auto", created_at=now)
            db.add(conv)
            db.commit()
            cid = str(conv.id)
        stages = {}
        for name, overrides in ((base, None), (forced, O.RESCUE_CONDITION[1])):
            with SessionLocal() as db:
                stages[name] = reader.read(db, cid, ask, "full", now, fixed_budget=budget, overrides=overrides)
        for name, stage in stages.items():
            R.write_unit(R.unit_path(out, name, ask["id"]), dict(
                policy=POLICY, history="lme-oracle", condition=name, ask=ask, checkpoint=None, question_time=now,
                decay_overlay="live", stage=stage, reread=dict(mode=mode, database=database,
                                                                restore_seconds=round(restored, 1))))
        print(json.dumps(dict(question=q, restore_s=round(restored, 1), total_s=round(time.time() - started, 1),
                              plain=stages[base]["gate"].get("source_action"),
                              forced=stages[forced]["gate"].get("source_action"),
                              forced_selected=len(stages[forced].get("selected") or []))), flush=True)
    return 0


def reread_report(mode, qids):
    """The re-read beside FINAL: the plain read must reproduce FINAL's decision and its candidates."""
    from experiments.z2.read_passes import unit_path
    out = REREAD[mode]
    base, forced = reread_conditions(mode)
    units = {u["ask"]["id"]: u for u in final_units().values()}
    rows = []
    for q in qids:
        pb, pf = unit_path(out, base, q), unit_path(out, forced, q)
        if not (pb.exists() and pf.exists()):
            rows.append(dict(question=q, status="missing"))
            continue
        b, f = json.loads(pb.read_text())["stage"], json.loads(pf.read_text())["stage"]
        row = dict(question=q, plain_action=b["gate"].get("source_action"), forced_action=f["gate"].get("source_action"),
                   plain_selected=len(b.get("selected") or []), forced_selected=len(f.get("selected") or []),
                   forced_context_chars=len(evidence(f["prompt_messages"])))
        if mode == "rescue":
            fin = units[q]["stage"]
            sha = lambda s: [x.get("rendered_text_sha256") for x in s.get("budgeted") or []]
            row.update(final_action=fin["gate"].get("source_action"),
                       reproduces_final=(b["gate"].get("source_action") == fin["gate"].get("source_action")
                                         and b["gate"].get("rescue_best_score") == fin["gate"].get("rescue_best_score")
                                         and sha(b) == sha(fin) and evidence(b["prompt_messages"])
                                         == evidence(fin["prompt_messages"])))
        rows.append(row)
    return dict(policy=POLICY, mode=mode, questions=len(qids), rows=rows,
                reproduces_final=(sum(r.get("reproduces_final", False) for r in rows) if mode == "rescue" else None))


# ── the official prompts ──────────────────────────────────────────────────────────────────────────────────

def _unit(ask, condition, history, source, **extra):
    return dict(ask=ask, condition=condition, checkpoint=None, history="lme-oracle", policy=POLICY,
                source_unit=str(source.relative_to(ROOT)), source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                stage=dict(prompt_messages=[{"role": "user", "content": lme_prompt(history, ask["question_date"],
                                                                                     ask["question"])}],
                           context_chars=len(history)), **extra)


def lme_lanes():
    """lane -> [(condition, file name, unit)]. `full`: FINAL's read, or its bar-off re-read where FINAL withheld;
    `full_as_decided`: the empty history ICE gave those. `full_b2000` likewise, once the 2K re-read is complete."""
    from experiments.z2.read_passes import unit_path
    lanes = defaultdict(list)
    finals = final_units()
    for name, fin in finals.items():
        ask = fin["ask"]
        path = LME_FINAL / "units" / "full" / name
        if not withheld(fin["stage"]):
            lanes["full"].append(("full", name, _unit(ask, "full", evidence(fin["stage"]["prompt_messages"]), path)))
            continue
        forced = unit_path(REREAD["rescue"], "full_rescue", ask["id"])
        if not forced.exists():
            raise SystemExit(f"{ask['id']} was withheld in FINAL and has no bar-off re-read yet (lme-reread --mode rescue)")
        f = json.loads(forced.read_text())
        lanes["full"].append(("full", name, _unit(ask, "full", evidence(f["stage"]["prompt_messages"]), forced,
                                                   forced_from_withheld=True)))
        lanes["full"].append(("full_as_decided", name, _unit(ask, "full_as_decided", "", path)))
    two = [unit_path(REREAD["b2000"], c, f["ask"]["id"]) for f in finals.values() for c in reread_conditions("b2000")]
    if all(p.exists() for p in two):
        for name, fin in finals.items():
            ask = fin["ask"]
            plain = unit_path(REREAD["b2000"], "full_b2000", ask["id"])
            stage = json.loads(plain.read_text())["stage"]
            if not withheld(stage):
                lanes["full_b2000"].append(("full_b2000", name, _unit(ask, "full_b2000", evidence(stage["prompt_messages"]),
                                                                      plain)))
                continue
            forced = unit_path(REREAD["b2000"], "full_b2000_rescue", ask["id"])
            f = json.loads(forced.read_text())
            lanes["full_b2000"].append(("full_b2000", name, _unit(ask, "full_b2000", evidence(f["stage"]["prompt_messages"]),
                                                                  forced, forced_from_withheld=True)))
            lanes["full_b2000"].append(("full_b2000_as_decided", name, _unit(ask, "full_b2000_as_decided", "", plain)))
    return lanes


def official_dir(dry=None):
    return RUN / ("lme-official" + (f"-dry{dry}" if dry else ""))


def lme_build(dry=None):
    """New units (answers.py format); never overwrites different content. A dry run: the first *dry* of `full`."""
    out = official_dir(dry)
    lanes = lme_lanes()
    items = [x for lane in lanes.values() for x in lane]
    if dry:
        items = [x for x in lanes["full"] if x[0] == "full"][:dry]
    counts = defaultdict(int)
    for condition, name, unit in items:
        text = json.dumps(unit, indent=1, ensure_ascii=False) + "\n"
        path = out / "units" / condition / name
        if path.exists() and path.read_text() != text:
            raise SystemExit(f"{path} exists with different content — not overwritten")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        counts[condition] += 1
    report = dict(policy=POLICY, units=dict(counts), withheld_forced={
        lane: sorted(u["ask"]["id"] for c, _, u in rows if c.endswith("_as_decided")) for lane, rows in lanes.items()})
    (out / "build.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


def answers_dir(dry=None):
    return RUN / ("cloud-answers-lme-official" + (f"-dry{dry}" if dry else ""))


# ── the judges ────────────────────────────────────────────────────────────────────────────────────────────

def _durable(store):
    done = {}
    if store.exists():
        for line in store.read_text().splitlines():
            if line.strip():
                row = json.loads(line)
                done[row["key"]] = row
    return done


def _run_jobs(jobs, store, one, workers=JUDGE_WORKERS):
    """Rows appended as each call returns (resumable: a key in the store is never called again)."""
    lock = threading.Lock()
    store.parent.mkdir(parents=True, exist_ok=True)

    def work(job):
        row = one(job)
        with lock, open(store, "a") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(work, jobs))


def _usage(result):
    u = result.usage if isinstance(result.usage, dict) else {}
    return dict(prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                served_model=u.get("served_model"))


def lme_judge(dry=None):
    from experiments.lme.score import get_anscheck_prompt
    from experiments.locomo.grade import contexts
    from experiments.z2.profiles import generator
    out = RUN / ("lme-official-judge" + (f"-dry{dry}" if dry else ""))
    store = out / "judge.jsonl"
    done = _durable(store)
    jobs = [(f"{u['condition']}|{u['ask']['id']}", u, a["text"]) for u, a in contexts(official_dir(dry), answers_dir(dry))
            if a.get("finish") == "complete" and f"{u['condition']}|{u['ask']['id']}" not in done]
    if jobs:
        judge = generator("gpt4o-judge")

        def one(job):
            key, unit, hyp = job
            ask = unit["ask"]
            prompt = get_anscheck_prompt(ask["type"], ask["question"], ask["answer"], hyp,
                                         abstention=bool(ask.get("abstention")))
            result = judge.generate([{"role": "user", "content": prompt}], temperature=0, max_output_tokens=10)
            return dict(key=key, condition=unit["condition"], question=ask["id"], type=ask["type"],
                        abstention=bool(ask.get("abstention")), correct="yes" in result.text.lower(),
                        reply=result.text, **_usage(result))
        _run_jobs(jobs, store, one)
    rows = _durable(store)
    build = json.loads((official_dir(dry) / "build.json").read_text())
    report = dict(policy=POLICY, judged=len(rows), lanes={})
    for lane, forced in build["withheld_forced"].items():
        official = {r["question"]: r for r in rows.values() if r["condition"] == lane}
        decided = dict(official, **{r["question"]: r for r in rows.values() if r["condition"] == lane + "_as_decided"})
        report["lanes"][lane] = dict(official=_accuracy(official.values()), as_ice_decided=_accuracy(decided.values()),
                                     withheld_questions=forced,
                                     withheld_official={q: official[q]["correct"] for q in forced if q in official},
                                     withheld_as_decided={q: decided[q]["correct"] for q in forced if q in decided})
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


# ── revision 30: Muse 1.2's LongMemEval answers (FINAL's) under the official judge ─────────────────────────

MUSE_FORCED = RUN / "lme-muse-forced"                # the withheld questions, FINAL's own frame, memory forced
MUSE_JUDGE = RUN / "lme-official-judge-muse"


def lme_muse_build():
    """The questions ICE's last check withheld in FINAL, in FINAL's own prompt with the bar-off memory
    (lme-reread's `full_rescue`, unchanged): one new unit each. The plain re-read beside it must be FINAL's prompt
    byte for byte, and the forced one may differ from it only by the added memory."""
    from experiments.z2.read_passes import unit_path, write_unit
    n = 0
    for name, fin in final_units().items():
        if not withheld(fin["stage"]):
            continue
        q = fin["ask"]["id"]
        plain = json.loads(unit_path(REREAD["rescue"], "full", q).read_text())["stage"]["prompt_messages"]
        forced = json.loads(unit_path(REREAD["rescue"], "full_rescue", q).read_text())
        msgs, final_msgs = forced["stage"]["prompt_messages"], fin["stage"]["prompt_messages"]
        if plain != final_msgs:
            raise SystemExit(f"{q}: the plain re-read is not FINAL's prompt")
        if msgs[0] != final_msgs[0] or msgs[-1] != final_msgs[-1] or not evidence(msgs):
            raise SystemExit(f"{q}: the forced prompt differs from FINAL's beyond its memory")
        write_unit(MUSE_FORCED / "units" / "full_forced" / name, dict(forced, condition="full_forced", policy=POLICY))
        n += 1
    report = dict(policy=POLICY, units=dict(full_forced=n))
    (MUSE_FORCED / "build.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


def lme_muse_judge():
    """The official judge (as lme_judge) over FINAL's 100 ICE answers by Muse 1.2 and its re-answers of the
    withheld questions. `forced`: the 100 with those re-answers in place; `as_ice_decided`: FINAL's 100 as they are."""
    from experiments.lme.score import get_anscheck_prompt
    from experiments.locomo.grade import contexts
    from experiments.z2.profiles import generator
    pairs = [(u, a) for u, a in contexts(LME_FINAL, RUN / "cloud-answers-lmes") if u["condition"] == "full"]
    pairs += list(contexts(MUSE_FORCED, RUN / "cloud-answers-lme-muse-forced"))
    store = MUSE_JUDGE / "judge.jsonl"
    done = _durable(store)
    jobs = [(u, a) for u, a in pairs
            if a.get("finish") == "complete" and f"{u['condition']}|{u['ask']['id']}" not in done]
    if jobs:
        judge = generator("gpt4o-judge")

        def one(job):
            unit, answer = job
            ask = unit["ask"]
            prompt = get_anscheck_prompt(ask["type"], ask["question"], ask["answer"], answer["text"],
                                         abstention=bool(ask.get("abstention")))
            result = judge.generate([{"role": "user", "content": prompt}], temperature=0, max_output_tokens=10)
            return dict(key=f"{unit['condition']}|{ask['id']}", condition=unit["condition"], question=ask["id"],
                        type=ask["type"], abstention=bool(ask.get("abstention")), correct="yes" in result.text.lower(),
                        reply=result.text, **_usage(result))
        _run_jobs(jobs, store, one)
    rows = _durable(store).values()
    decided = {r["question"]: r for r in rows if r["condition"] == "full"}
    reans = {r["question"]: r for r in rows if r["condition"] == "full_forced"}
    if len(decided) != 100 or len(reans) != sum(withheld(u["stage"]) for u in final_units().values()):
        raise SystemExit(f"incomplete: {len(decided)} of 100 FINAL answers and {len(reans)} re-answers judged")
    report = dict(policy=POLICY, forced=_accuracy(dict(decided, **reans).values()), as_ice_decided=_accuracy(decided.values()),
                  withheld_forced={q: r["correct"] for q, r in reans.items()},
                  withheld_as_decided={q: decided[q]["correct"] for q in reans})
    (MUSE_JUDGE / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


# ── revision 37: every Muse 1.2 answer FINAL saved on the two benchmarks under the official / field judge ────────

MUSE_BASELINES = ("bare_vector", "full_context", "all_evidence")     # ICE's are revision 30's; undated, as FINAL's reads
MUSE_ALL_JUDGE = RUN / "lme-official-judge-muse-baselines"


def lme_muse_baselines():
    """LongMemEval's official judge over FINAL's Muse 1.2 answers of the conditions that are not ICE (plain vector
    search, full context, LongMemEval's own answer sessions): the same 100 questions and the same prompts as ICE's in revision 30."""
    from experiments.lme.score import get_anscheck_prompt
    from experiments.locomo.grade import contexts
    from experiments.z2.profiles import generator
    pairs = [(u, a) for u, a in contexts(LME_FINAL, RUN / "cloud-answers-lmes") if u["condition"] in MUSE_BASELINES]
    store = MUSE_ALL_JUDGE / "judge.jsonl"
    done = _durable(store)
    jobs = [(u, a) for u, a in pairs
            if a.get("finish") == "complete" and f"{u['condition']}|{u['ask']['id']}" not in done]
    if jobs:
        judge = generator("gpt4o-judge")

        def one(job):
            unit, answer = job
            ask = unit["ask"]
            prompt = get_anscheck_prompt(ask["type"], ask["question"], ask["answer"], answer["text"],
                                         abstention=bool(ask.get("abstention")))
            result = judge.generate([{"role": "user", "content": prompt}], temperature=0, max_output_tokens=10)
            return dict(key=f"{unit['condition']}|{ask['id']}", condition=unit["condition"], question=ask["id"],
                        type=ask["type"], abstention=bool(ask.get("abstention")), correct="yes" in result.text.lower(),
                        reply=result.text, **_usage(result))
        _run_jobs(jobs, store, one)
    rows = list(_durable(store).values())
    expected = len([1 for u, a in pairs if a.get("finish") == "complete"])
    if len(rows) < expected:
        raise SystemExit(f"incomplete: {len(rows)} of {expected} judged")
    report = dict(policy=POLICY, judged=len(rows), not_complete=len(pairs) - expected,
                  by_condition={c: _accuracy(r for r in rows if r["condition"] == c) for c in MUSE_BASELINES})
    (MUSE_ALL_JUDGE / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


# LoCoMo: FINAL's Muse 1.2 answers (FINAL's own prompts, not Mem0's short ones), every condition and memory system
J_ALL_JUDGE = RUN / "locomo-j-final-gpt4omini"
J_ALL_SYSTEMS = ("mem0", "graphiti", "amem")
J_ALL_CONDITIONS = ("full_default", "full_b2000", "bare_vector", "long_context")


def locomo_final_items():
    from experiments.locomo.grade import contexts
    for part in (("", J_ALL_CONDITIONS), *((s, None) for s in J_ALL_SYSTEMS)):
        for sid in LOCOMO_SIDS:
            occ = {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o
                   for o in json.loads((ROOT / f"logs/final-locomo/{sid}/occurrences.json").read_text())}
            units = RUN / (f"local-baseline-{part[0]}-LOCOMO-{sid}" if part[0] else f"local-read-LOCOMO-{sid}")
            answers = RUN / (f"cloud-answers-baseline-{part[0]}-LOCOMO-{sid}" if part[0] else f"cloud-answers-LOCOMO-{sid}")
            for unit, answer in contexts(units, answers):
                o = occ.get(unit["ask"]["id"])
                cond = part[0] or unit["condition"]
                if o and o.get("category") in (1, 2, 3, 4) and answer.get("finish") == "complete" and (part[0] or cond in J_ALL_CONDITIONS):
                    yield f"{sid}|{cond}|{unit['ask']['id']}", cond, o, answer["text"]


def _accuracy(rows):
    rows = list(rows)
    by = defaultdict(list)
    for r in rows:
        by["abstention" if r["abstention"] else r["type"]].append(r["correct"])
    return dict(n=len(rows), accuracy=round(statistics.fmean(r["correct"] for r in rows), 4) if rows else None,
                by_type={k: dict(n=len(v), accuracy=round(statistics.fmean(v), 4)) for k, v in sorted(by.items())})


# LoCoMo J setups: answers (a locomo_short variant) -> judge role -> output folder. "4omini" is revision 26's
# run; "41mini" revision 27's (GPT-4.1-mini answers the 2K condition, GPT-4.1-mini judges); "muse" revision 28's.
J_SETUPS = {"4omini": ("zep4omini", "gpt4omini-json", "locomo-j-official"),
            "41mini": ("zep41mini", "gpt41mini-json", "locomo-j-zep41mini-gpt41mini"),
            # revision 28: Muse 1.2's answers to the same zep prompts (revision 23's second run), judged as in 26
            "muse": ("zep", "gpt4omini-json", "locomo-j-zep-gpt4omini"),
            # revision 37: FINAL's own Muse 1.2 answers, every condition and memory system, judged as in 26
            "final": ("final", "gpt4omini-json", "locomo-j-final-gpt4omini")}
DRY41 = RUN / "short-read-LOCOMO-zep41mini-dry"      # 5 of conv-26's 2K zep prompts, byte for byte


def build_dry41(n=5):
    from experiments.final import locomo_short as LS
    src = sorted((LS.short_dir("conv-26", "zep") / "units" / "full_b2000").glob("*.json"))[:n]
    for path in src:
        out = DRY41 / "units" / "full_b2000" / path.name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(path.read_bytes())
    (DRY41 / "build.json").write_text(json.dumps(dict(policy=POLICY, units=len(src)), indent=1) + "\n")
    return dict(units=len(src))


def locomo_items(variant="zep4omini", dry=False):
    from experiments.final import locomo_short as LS
    from experiments.locomo.grade import contexts
    for sid in (("conv-26",) if dry else LOCOMO_SIDS):
        occ = {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o
               for o in json.loads((ROOT / f"logs/final-locomo/{sid}/occurrences.json").read_text())}
        units, answers = ((DRY41, RUN / "cloud-answers-LOCOMO-zep41mini-dry") if dry
                          else (LS.short_dir(sid, variant), LS.answers_dir(sid, variant)))
        for unit, answer in contexts(units, answers):
            o = occ.get(unit["ask"]["id"])
            if o is None:
                raise SystemExit(f"{sid}: no LoCoMo occurrence for {unit['ask']['id']}")
            if o.get("category") in (1, 2, 3, 4) and answer.get("finish") == "complete":
                yield f"{sid}|{unit['condition']}|{unit['ask']['id']}", unit["condition"], o, answer["text"]


def locomo_j(dry=None, setup="4omini"):
    from experiments.locomo.grade import J_PROMPT, label
    from experiments.z2.profiles import generator
    variant, role, name = J_SETUPS[setup]
    items_of = locomo_final_items if setup == "final" else (lambda: locomo_items(variant, dry=bool(dry) and setup == "41mini"))
    out = RUN / (name + (f"-dry{dry}" if dry else ""))
    store = out / "j.jsonl"
    done = _durable(store)
    items = list(items_of())[: dry or None]
    jobs = [i for i in items if i[0] not in done]
    if jobs:
        judge = generator(role)

        def one(job):
            key, cond, o, text = job
            prompt = J_PROMPT.format(question=o["question"], gold_answer=str(o["reference"]["answer"]),
                                     generated_answer=text)
            result = judge.generate([{"role": "user", "content": prompt}], temperature=0, max_output_tokens=300)
            return dict(key=key, condition=cond, category=o["category"], j=label(result.text), reply=result.text,
                        **_usage(result))
        _run_jobs(jobs, store, one)
    rows = list(_durable(store).values())
    report = dict(policy=POLICY, setup=setup, answers=variant, judge=role, judged=len(rows), by_condition={})
    for cond in sorted({r["condition"] for r in rows}):
        g = [r for r in rows if r["condition"] == cond and r["j"] is not None]
        by = defaultdict(list)
        for r in g:
            by[r["category"]].append(r["j"])
        report["by_condition"][cond] = dict(
            judged=len(g), unlabelled=sum(1 for r in rows if r["condition"] == cond and r["j"] is None),
            j=round(statistics.fmean(r["j"] for r in g), 4) if g else None,
            by_category={str(k): dict(n=len(v), j=round(statistics.fmean(v), 4)) for k, v in sorted(by.items())})
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


# ── the token count (o200k_base — the GPT-4o family's tokenizer) ──────────────────────────────────────────

def tokens():
    import tiktoken
    from experiments.lme.score import get_anscheck_prompt
    from experiments.locomo.grade import J_PROMPT
    enc = tiktoken.get_encoding("o200k_base")
    n = lambda s: len(enc.encode(s))
    finals = final_units()
    answer_in = [n(lme_prompt(evidence(u["stage"]["prompt_messages"]), u["ask"]["question_date"], u["ask"]["question"]))
                 for u in finals.values()]
    judge_in = [n(get_anscheck_prompt(u["ask"]["type"], u["ask"]["question"], u["ask"]["answer"], "",
                                      abstention=bool(u["ask"].get("abstention")))) for u in finals.values()]
    j_in = [n(J_PROMPT.format(question=o["question"], gold_answer=str(o["reference"]["answer"]), generated_answer=t))
            for _, _, o, t in locomo_items()]
    return dict(tokenizer="o200k_base", lme_answer_prompts=dict(n=len(answer_in), total=sum(answer_in),
                                                                  mean=round(statistics.fmean(answer_in)),
                                                                  max=max(answer_in)),
                lme_judge_prompts_without_answer=dict(n=len(judge_in), total=sum(judge_in)),
                locomo_j_prompts=dict(n=len(j_in), total=sum(j_in), mean=round(statistics.fmean(j_in))))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("action", choices=("lme-reread", "lme-reread-child", "lme-build", "lme-judge", "locomo-j",
                                           "locomo41-dry-build", "lme-muse-build", "lme-muse-judge", "lme-muse-baselines", "tokens"))
    parser.add_argument("--setup", choices=tuple(J_SETUPS), default="4omini", help="LoCoMo J: answers + judge")
    parser.add_argument("--mode", choices=tuple(REREAD), default="rescue")
    parser.add_argument("--database")
    parser.add_argument("--questions", nargs="*")
    parser.add_argument("--dry", type=int, help="a dry run on the first N items (own folders)")
    args = parser.parse_args()
    if args.action == "lme-reread-child":
        return reread_child(args.mode, args.database, args.questions)
    fn = {"lme-reread": lambda: reread(args.mode, args.questions), "lme-build": lambda: lme_build(args.dry),
          "lme-judge": lambda: lme_judge(args.dry),
          "locomo-j": lambda: locomo_j(args.dry, args.setup), "locomo41-dry-build": build_dry41,
          "lme-muse-build": lme_muse_build, "lme-muse-judge": lme_muse_judge,
          "lme-muse-baselines": lme_muse_baselines, "tokens": tokens}
    print(json.dumps(fn[args.action](), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
