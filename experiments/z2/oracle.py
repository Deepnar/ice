"""Z2 S12: the LongMemEval oracle on the current system (spec D12, V3_POST_RESEED_REPAIR §2.6).

The pinned public oracle file (500 questions; evidence sessions only — no distractor
sessions, unlike LongMemEval-S) is replayed one question at a time:

1. the scratch store is wiped (each question's history is independent);
2. its sessions, sorted by date (the file does not order them), each become their own
   ICE conversation — the shape v2's corrected adapter established; flattening them
   into one conversation measures within-chat memory instead — and are replayed through
   `seed_v3.run` as in Z2's semi-LSREP: every turn through the whole pipeline with its
   writes kept, the recorded reply stored and post-flighted, maintenance on its cadence,
   live decay. Turns inside a session are TURN_GAP apart from the session's date;
3. at the question date (overdue maintenance run then, on that clock) the question is
   read from a fresh, empty conversation — no recent window, so the answer must come
   from memory — under full ICE, warm vector, recent-only and bare vector, plus the
   all-evidence control: every supplied session given straight to the same answerer
   (an answer the answerer cannot fit is recorded, never truncated);
4. what decay did to the evidence turns by question time (decay score, archived, cold)
   is recorded per question, so a miss caused by decay is visible.

Units use read_passes' format, so `answers.py` answers them; `grade_oracle` grades them
with LongMemEval's own judge prompts (experiments/lme/score.py, verbatim) by Muse —
within-study, non-official (the official GPT-4o judge is not used) — plus the
qualified Muse grader against the answer and the turns that hold it (`has_answer`).
Every question is a durable unit: a crash re-runs only the question in flight.

    uv run --no-sync python experiments/z2/oracle.py run --database ice_z2_main_lme --out logs/z2-run-main/s12
"""

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

POLICY = "ice-z2-lme-oracle-1"
DATA = ROOT / "experiments/lme/data/longmemeval_oracle"
MANIFEST = ROOT / "experiments/lme/data/MANIFEST.json"
# FINAL (Z3 D3) runs the same machinery on LongMemEval-S's pinned 100-instance slice.
DATASETS = {"oracle": ("longmemeval_oracle", "ice-z2-lme-oracle-1"),
            "s": ("longmemeval_s", "ice-final-lme-s-1")}
DATASET = "oracle"


def select_dataset(name):
    """Point the module at one pinned LongMemEval file (and its policy tag)."""
    global DATA, POLICY, DATASET
    key, POLICY = DATASETS[name]
    DATA, DATASET = ROOT / "experiments/lme/data" / key, name
TURN_GAP = timedelta(minutes=2)
GAP_FALLBACKS = [timedelta(minutes=1), timedelta(seconds=30), timedelta(seconds=10), timedelta(seconds=1)]
CONDITIONS = ("full", "warm_vector", "recent_only", "bare_vector", "all_evidence")
ARMS = {"full": "full", "warm_vector": "vector_only", "recent_only": "recent_only"}
# FINAL's LongMemEval-S slice (2026-10-28): run the way LongMemEval's own field runs it — ICE,
# plain vector search, full context (every haystack session, ~115K tokens) and LongMemEval's own
# oracle setting (only the answer sessions). recent_only is read only as the others' prompt frame;
# FINAL does not answer it.
CONDITIONS_S = ("full", "recent_only", "bare_vector", "all_evidence", "full_context")
ARMS_S = {"full": "full", "recent_only": "recent_only"}
# R10 (Z2 F4, 2026-11-01), --rescue-read: full ICE with the reranker rescue and its bar off, beside
# "full" in the same run; every rescue's best score is recorded, so any bar is replayed from one read.
RESCUE_CONDITION = ("full_rescue_reranker", {"memory_source_rescue_mode": "reranker",
                                             "memory_source_rescue_min_score": -1000.0})
RESCUE_READ = False


def conditions_now():
    base = CONDITIONS_S if DATASET == "s" else CONDITIONS
    return base + ((RESCUE_CONDITION[0],) if RESCUE_READ else ())


# ── the dataset ─────────────────────────────────────────────────────────────

def load_instances(path=None, manifest=MANIFEST):
    """The pinned LongMemEval file, refused if its bytes are not the manifest's."""
    path, key = path or DATA, DATASETS[DATASET][0]
    expected = json.loads(Path(manifest).read_text())["files"][key]["sha256"]
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"{key} differs from its pinned sha256")
    data = json.loads(raw)
    if len(data) != 500:
        raise ValueError(f"expected 500 instances, found {len(data)}")
    return data


def parse_date(raw):
    """LongMemEval dates look like '2023/05/20 (Sat) 02:21'."""
    cleaned = " ".join(p for p in (raw or "").split() if not p.startswith("("))
    for fmt in ("%Y/%m/%d %H:%M", "%Y/%m/%d"):
        try:
            return datetime.strptime(cleaned, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    raise ValueError(f"unparseable LongMemEval date {raw!r}")


def pairs(session):
    """(user, assistant, has_answer) pairs; an unpaired turn is kept with an empty side."""
    out, pending = [], None
    for turn in session:
        role, content, marked = turn.get("role"), turn.get("content") or "", bool(turn.get("has_answer"))
        if role == "user":
            if pending is not None:
                out.append((pending[0], "", pending[1]))
            pending = (content, marked)
        elif role == "assistant":
            user, user_marked = pending if pending is not None else ("", False)
            out.append((user, content, user_marked or marked))
            pending = None
    if pending is not None:
        out.append((pending[0], "", pending[1]))
    return out


def layout(inst, gap=TURN_GAP):
    """Sessions sorted by date as seed_v3 conversations, plus the question time. *gap*: the time
    between turns (TURN_GAP; smaller only to keep a same-day question on its own date, below)."""
    sessions, answer_sessions = [], set(inst.get("answer_session_ids") or [])
    for index, messages in enumerate(inst["haystack_sessions"]):
        sessions.append(dict(index=index, session_id=inst["haystack_session_ids"][index],
                             start=parse_date(inst["haystack_dates"][index]), pairs=pairs(messages)))
    sessions.sort(key=lambda s: (s["start"], s["index"]))
    # LongMemEval-S ships sessions with no messages (252 across 90 of FINAL's 100 questions, none an
    # answer session; the oracle file has none): nothing to replay, and an empty conversation crashed
    # seed_v3. Left out and counted (2026-10-31, found by the FINAL trial).
    empty = [s["session_id"] for s in sessions if not s["pairs"]]
    sessions = [s for s in sessions if s["pairs"]]
    conversations, evidence, previous_end = {}, [], None
    for k, s in enumerate(sessions):
        slug = f"lme{k:02d}"
        start = s["start"] if previous_end is None or s["start"] > previous_end else previous_end + gap
        rows = []
        for n, (user, assistant, marked) in enumerate(s["pairs"], 1):
            rows.append(dict(turn_number=n, timestamp=start + (n - 1) * gap, ts_provenance="original",
                             prompt=user, response=assistant))
            if marked:
                evidence.append(dict(slug=slug, turn=n, session_id=s["session_id"]))
        conversations[slug] = rows
        previous_end = rows[-1]["timestamp"] if rows else previous_end
    asked = parse_date(inst["question_date"])
    question_time, moved = asked, None
    if previous_end is not None and asked <= previous_end and sessions \
            and asked.date() >= sessions[-1]["start"].date():
        # FINAL revision 14 (2026-11-14): LongMemEval asks on its history's LAST DAY and gives that day's
        # sessions hours, some after the question (evidence among them), and our 2-minute turn spacing
        # pushes a session past a question asked minutes after it starts — 23 of FINAL's 100 were
        # dropped this way. Same day: ask just after the replayed history ends (the date is unchanged;
        # LongMemEval itself feeds every haystack session). A later day stays never-replayable.
        question_time = previous_end + gap
        if question_time.date() != asked.date():
            # the spaced-out turns run past midnight: pack them closer so the question keeps its date
            # (a day off changes a temporal question's answer); 6 of the 23, all others unchanged
            smaller = [g for g in GAP_FALLBACKS if g < gap]
            if smaller:
                return layout(inst, smaller[0])
            question_time = previous_end            # nothing fits: stays never-replayable below
        moved = round((question_time - asked).total_seconds() / 60)
    return dict(conversations=conversations, evidence=evidence, question_time=question_time,
                question_time_moved_minutes=moved, turn_gap_seconds=int(gap.total_seconds()),
                sessions=[dict(slug=f"lme{k:02d}", session_id=s["session_id"], start=s["start"].isoformat(),
                               evidence=s["session_id"] in answer_sessions)
                          for k, s in enumerate(sessions)],
                empty_sessions=empty, eligible=previous_end is None or question_time > previous_end)


def ask_of(inst):
    return dict(id=inst["question_id"], question=inst["question"], kind="question", type=inst["question_type"],
                checkpoint_turn=None, answer=inst["answer"], abstention=inst["question_id"].endswith("_abs"),
                question_date=inst["question_date"])


# ── one question ────────────────────────────────────────────────────────────

def wipe(engine):
    from sqlalchemy import text
    from src.memory.models import Base
    from experiments.z2.profile_write_path import SCRATCH_PREFIXES
    if not engine.url.database.startswith(SCRATCH_PREFIXES):
        raise RuntimeError("wipe refused outside an ice_z2_/ice_final_ scratch database")
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE " + ", ".join(f'"{t}"' for t in Base.metadata.tables) + " RESTART IDENTITY CASCADE"))


def resumable(directory):
    """An unfinished question that left a durable checkpoint: seed_v3 saves the store at the end
    of every session, so a stop loses at most the session in flight, not the whole question."""
    return (directory / "seed.recovery" / "current.json").exists() and (directory / "seed.jsonl").exists()


def checkpoint_turns(directory):
    """Turns the last durable checkpoint holds — where a resume really continues from (the trace
    may run past it; seed_v3 cuts the trace back to it)."""
    recovery = directory / "seed.recovery"
    generation = json.loads((recovery / "current.json").read_text())["generation"]
    return sum(json.loads((recovery / generation / "recovery.json").read_text())["state"]["completed"].values())


def replay_finished(directory):
    """The trace ends in seed_v3's `complete` event: the stop came during the reads."""
    with (directory / "seed.jsonl").open() as trace:
        return any('"event": "complete"' in line for line in trace)


def restore_final(directory):
    """The reads write a query conversation into the store; put back the replay's last checkpoint
    (taken after the question-time maintenance) before the reads run again."""
    from scripts.z1 import snapshot
    generation = json.loads((directory / "seed.recovery" / "current.json").read_text())["generation"]
    with patch.object(snapshot, "SNAPDIR", directory / "seed.recovery" / generation):
        if snapshot.restore("store"):
            raise RuntimeError("could not restore the finished replay's store")


def replay(inst, plan, directory, resume=False):
    """Every session through seed_v3.run; overdue maintenance at the question time. *resume*
    continues from the last durable checkpoint (seed_v3 --resume: restores the store, cuts the
    trace back to it); the checkpoint identity refuses a changed writer, settings or input."""
    from scripts.z1 import seed_v3
    from experiments.z2.replay import boundary_clock
    convs = plan["conversations"]
    last_slug = list(convs)[-1]
    last_turn = convs[last_slug][-1]["turn_number"]
    real = seed_v3.due_maintenance

    def maintenance(db, sink, source_time, conversation_id, last_run, recovery=None, context=None):
        result = real(db, sink, source_time, conversation_id, last_run, recovery, context)
        context = context or {}
        if context.get("conversation") == last_slug and context.get("turn") == last_turn:
            with boundary_clock(plan["question_time"], db.get_bind()):
                real(db, sink, plan["question_time"], conversation_id, last_run, recovery,
                     dict(context, stage="question_time"))
        return result

    args = SimpleNamespace(out=str((directory / "seed.jsonl").relative_to(ROOT)), resume=resume, checkpoint_every=100_000,
                           checkpoint_dir=str((directory / "seed.recovery").relative_to(ROOT)),
                           worker_failure_policy="continue", development_repeat_review=None, limit=0,
                           conversation=None, no_maintenance=False, no_probe_controls=True, probe_panel="immediate")
    with patch.object(seed_v3, "due_maintenance", maintenance), \
            patch.dict(seed_v3.SOURCE_TIMESTAMP_PROVENANCE, {slug: "original" for slug in convs}):
        code = seed_v3.run(args, convs, {}, expected_turns={s: len(r) for s, r in convs.items()},
                           input_files=[DATA], selected_plan=dict(policy=POLICY, question_id=inst["question_id"]))
    if code:
        raise RuntimeError(f"replay exited {code}")


def evidence_state(db, plan):
    """Decay state of the turns holding the answer, at question time."""
    from sqlalchemy import text
    keys = {f"z1seed-{e['slug']}-{e['turn']}" for e in plan["evidence"]}
    live = {r.idempotency_key: dict(decay_score=r.decay_score, archived=bool(r.is_archived)) for r in db.execute(text(
        "SELECT idempotency_key, decay_score, is_archived FROM episodic_memory WHERE idempotency_key = ANY(:k)"),
        {"k": list(keys)})}
    cold = {r[0] for r in db.execute(text("SELECT idempotency_key FROM cold_storage WHERE idempotency_key = ANY(:k)"),
                                     {"k": list(keys)})}
    return dict(turns=len(keys), live=len(live), archived=sum(v["archived"] for v in live.values()), cold=len(cold),
                missing=len(keys - set(live) - cold),
                min_decay=min((v["decay_score"] for v in live.values() if v["decay_score"] is not None), default=None))


def all_evidence_messages(recent_stage, plan, every=False):
    """recent_only's envelope with the evidence sessions as the evidence pair (in the
    oracle file every session is evidence; in LongMemEval-S only answer_session_ids).
    *every*: all sessions in date order — LongMemEval-S's full-context condition."""
    from experiments.z2.read_passes import CONTEXT_ACK, CONTEXT_HEADER
    parts = []
    for s in [s for s in plan["sessions"] if every or s.get("evidence", True)]:
        lines = [f"[Session {s['session_id']}, {s['start'][:16]}]"]
        for row in plan["conversations"][s["slug"]]:
            lines.append(f"User: {row['prompt']}\nAssistant: {row['response']}")
        parts.append("\n\n".join(lines))
    messages = [dict(m) for m in recent_stage["prompt_messages"]]
    return messages[:-1] + [{"role": "user", "content": f"{CONTEXT_HEADER}\n" + "\n\n".join(parts)},
                            {"role": "assistant", "content": CONTEXT_ACK}] + messages[-1:]


def read(inst, plan, out, reader):
    """The five conditions from a fresh, empty conversation at the question date."""
    import uuid
    from experiments.v3_repair.bare_vector import Chunk, Index, select
    from experiments.z2 import read_passes as R
    from src.api.db import SessionLocal
    from src.memory import tokens
    from src.memory.models import Conversation
    ask = ask_of(inst)
    now = plan["question_time"]
    with SessionLocal() as db:
        query = Conversation(id=uuid.uuid4(), memory_scope_type="auto", created_at=now)
        db.add(query)
        db.commit()
        qid = str(query.id)
    stages = {}
    for name, arm in (ARMS_S if DATASET == "s" else ARMS).items():
        with SessionLocal() as db:
            stages[name] = reader.read(db, qid, ask, arm, now)
    if RESCUE_READ:
        with SessionLocal() as db:
            stages[RESCUE_CONDITION[0]] = reader.read(db, qid, ask, "full", now, overrides=RESCUE_CONDITION[1])
    with SessionLocal() as db:
        decay = evidence_state(db, plan)
    # bare vector: every original message of every session, numbered across sessions
    chunks, number = [], 0
    for s in plan["sessions"]:
        for row in plan["conversations"][s["slug"]]:
            number += 1
            for role, text in (("user", row["prompt"]), ("assistant", row["response"])):
                if text.strip():
                    chunks.append(Chunk(number, role, 0, len(text), text))
    encode = lambda texts: reader.embedder.encode(texts, convert_to_tensor=False, batch_size=8, show_progress_bar=False)
    budget = stages["full"].get("retrieval_budget_if_retrieved")
    chosen = select(Index(encode), ask["question"], chunks, budget, None, tokens.count)
    stages["bare_vector"] = dict(prompt_messages=R.bare_messages(stages["recent_only"], chosen, ask["question"]),
                                 retrieval_budget=budget, selected_tokens=sum(tokens.count(c.render()) for c, _ in chosen),
                                 selected=[dict(turn=c.turn, role=c.role, score=sc) for c, sc in chosen])
    evidence = all_evidence_messages(stages["recent_only"], plan)
    stages["all_evidence"] = dict(prompt_messages=evidence, selected_tokens=None,
                                  prompt_tokens=tokens.count(json.dumps(evidence, ensure_ascii=False)))
    if DATASET == "s":
        everything = all_evidence_messages(stages["recent_only"], plan, every=True)
        stages["full_context"] = dict(prompt_messages=everything, selected_tokens=None,
                                      prompt_tokens=tokens.count(json.dumps(everything, ensure_ascii=False)))
    for name in conditions_now():
        R.write_unit(R.unit_path(out, name, ask["id"]), dict(
            policy=POLICY, history="lme-oracle", condition=name, ask=ask, checkpoint=None,
            question_time=now, decay_overlay="live", stage=stages[name], evidence_decay=decay))
    return decay


def run(out, *, limit=None, only=None, shard=None):
    """Child side: every pending question, one durable unit each; with *shard* (i, n) only the
    questions at positions i, i+n, ... — each worker its own scratch database (every question
    wipes and replays its own sessions, so they are independent)."""
    from sqlalchemy import create_engine
    from src.api.config import settings
    from experiments.z2.read_passes import Reader
    instances = load_instances()
    if only:
        instances = [i for i in instances if i["question_id"] in only]
    if limit:
        instances = instances[:limit]
    write_turn_plan(out, instances)
    if shard:
        instances = [inst for k, inst in enumerate(instances) if k % shard[1] == shard[0]]
    engine = create_engine(settings.database_url)
    reader = None
    failures, skipped = [], []
    for inst in instances:
        directory = out / "instances" / inst["question_id"]
        done = directory / "done.json"
        if done.exists():
            continue
        started = time.time()
        plan = layout(inst)
        if not plan["eligible"]:
            # never replayable: LongMemEval dates it inside its own history — skipped, not a failure
            # (a failure made the runner relaunch S12 forever; 44 of 500, 2026-10-29)
            skipped.append(dict(question_id=inst["question_id"], reason="question date is not after the history"))
            continue
        resume = directory.exists() and resumable(directory)
        before = checkpoint_turns(directory) if resume else 0
        if directory.exists() and not resume:
            shutil.rmtree(directory)                 # no checkpoint yet: nothing to continue from
        directory.mkdir(parents=True, exist_ok=True)
        try:
            if resume:
                print(f"resuming {inst['question_id']} after turn {before} (its last saved session)", flush=True)
                try:
                    if replay_finished(directory):
                        restore_final(directory)
                    replay(inst, plan, directory, resume=True)
                except ValueError as exc:
                    # Either the checkpoint refused (changed writer, settings or trace) or the
                    # replay itself raised after resuming — one exception type, so the message
                    # names both (2026-11-21: ten "cannot resume" lines were a blank turn
                    # failing the fact writer, not a checkpoint). Said every time.
                    print(f"WARNING: {inst['question_id']} resume stopped ({exc}): a refused checkpoint "
                          f"or an error in the replay; replaying it from turn 1", flush=True)
                    shutil.rmtree(directory)
                    directory.mkdir(parents=True)
                    before = 0
                    wipe(engine)
                    try:
                        replay(inst, plan, directory)
                    except Exception as again:
                        # the same failure from turn 1 is the replay's, not the checkpoint's
                        raise RuntimeError(f"fails from turn 1 too: {type(again).__name__}: {again}") from again
            else:
                wipe(engine)
                replay(inst, plan, directory)
            reader = reader or Reader()
            decay = read(inst, plan, out, reader)
        except Exception as exc:                     # this question only; the next run retries it
            failures.append(dict(question_id=inst["question_id"], reason=f"{type(exc).__name__}: {exc}"[:500]))
            continue
        turns = sum(len(r) for r in plan["conversations"].values())
        done.write_text(json.dumps(dict(policy=POLICY, question_id=inst["question_id"], turns=turns,
                                        sessions=len(plan["conversations"]),
                                        empty_sessions=len(plan["empty_sessions"]), evidence_decay=decay,
                                        seconds=round(time.time() - started),
                                        replayed_turns=turns - before, resumed_after=before,
                                        question_time_moved_minutes=plan["question_time_moved_minutes"],
                                        turn_gap_seconds=plan["turn_gap_seconds"]),
                                   default=str) + "\n")
        print(json.dumps(dict(question=inst["question_id"], seconds=round(time.time() - started),
                              evidence_decay=decay), default=str), flush=True)
    suffix = f"-{shard[0]}" if shard else ""
    (out / f"failures{suffix}.json").write_text(json.dumps(failures, indent=1) + "\n")
    (out / f"skipped{suffix}.json").write_text(json.dumps(skipped, indent=1) + "\n")
    return failures


def write_turn_plan(out, instances):
    """turn_plan.json: every replayable question and its turn count, so a meter can count turns —
    a question is ~250 turns and ~2.5 h, too coarse to watch. Every worker writes the same file."""
    plan = {}
    for inst in instances:
        laid = layout(inst)
        if laid["eligible"]:
            plan[inst["question_id"]] = sum(len(r) for r in laid["conversations"].values())
    path = Path(out) / "turn_plan.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".turn_plan.{os.getpid()}.tmp")
    temp.write_text(json.dumps(plan, indent=1, sort_keys=True) + "\n")
    temp.replace(path)


def written_turns(directory):
    """Turns this question's trace has written (a resumed trace was cut back to its checkpoint)."""
    trace = Path(directory) / "seed.jsonl"
    if not trace.exists():
        return 0
    with trace.open() as source:
        return sum(1 for line in source if '"event": "written"' in line)


def turn_progress(out):
    """Turns and questions done, from files only: finished questions count all their turns, an
    unfinished one the turns its trace has written. Totals come from turn_plan.json (None until a
    run has written it). seconds_per_turn: median over finished questions of seconds per turn
    replayed in that attempt, one worker's pace."""
    out = Path(out)
    path = out / "turn_plan.json"
    plan = json.loads(path.read_text()) if path.exists() else {}
    turns = questions = 0
    paces = []
    for directory in (out / "instances").glob("*") if (out / "instances").exists() else []:
        done = directory / "done.json"
        if done.exists():
            record = json.loads(done.read_text())
            questions += 1
            turns += record["turns"]
            replayed = record.get("replayed_turns", record["turns"])
            if replayed >= 50:                       # a short resumed tail is mostly the reads
                paces.append(record["seconds"] / replayed)
        else:
            turns += written_turns(directory)
    paces.sort()
    return dict(turns=turns, total_turns=sum(plan.values()) or None, questions=questions,
                total_questions=len(plan) or None, seconds_per_turn=paces[len(paces) // 2] if paces else None)


def progress(out, total=500):
    """(questions done, total) for the runner's meter, from files only; skipped questions
    (never replayable) leave the total."""
    skipped = {s["question_id"] for p in Path(out).glob("skipped*.json") for s in json.loads(p.read_text())}
    return len(list((Path(out) / "instances").glob("*/done.json"))), total - len(skipped)


# ── the memory-use sentence (post-FINAL exploratory, PUBLISHING 2026-11-16) ───────────

RELEVANCE = "instr_relevance"
# The base system prompt's closing words; settings.memory_use_instruction="relevance" appends the
# sentence right after them (src/api/prompt_assembler.py, the only place the setting acts).
RELEVANCE_ANCHOR = "response complete and well-grounded."


def relevance_units(units, out):
    """S9's `instr_relevance` condition for every finished question, made from its `full` unit:
    the same prompt with MEMORY_USE_RELEVANCE appended to the system prompt. No read is needed —
    the setting changes nothing else, and on S9's real reads all 271 `instr_relevance` prompts
    equal `full` + the sentence byte for byte (2026-11-21). Refuses a prompt without exactly one
    anchor, or one that already holds the sentence. Returns the number of units written."""
    from experiments.z2 import read_passes as R
    from src.api.prompt_assembler import MEMORY_USE_RELEVANCE
    sources = sorted((Path(units) / "units" / "full").glob("*.json"))
    if not sources:
        raise ValueError(f"no full units under {units}")
    for source in sources:
        unit = json.loads(source.read_text())
        messages = unit["stage"]["prompt_messages"]
        system = messages[0]
        if system.get("role") != "system" or system["content"].count(RELEVANCE_ANCHOR) != 1 \
                or MEMORY_USE_RELEVANCE in system["content"]:
            raise ValueError(f"{source.name}: system prompt is not the base one the sentence follows")
        system["content"] = system["content"].replace(RELEVANCE_ANCHOR, RELEVANCE_ANCHOR + MEMORY_USE_RELEVANCE)
        unit["condition"] = RELEVANCE
        unit["derived"] = dict(from_condition="full", from_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                               method="MEMORY_USE_RELEVANCE appended to the system prompt (no re-read)")
        R.write_unit(R.unit_path(out, RELEVANCE, unit["ask"]["id"]), unit)
    return len(sources)


# ── grading ─────────────────────────────────────────────────────────────────

def grade_oracle(units, answers, out, *, ask, ask_text, upstream_only=False, exclude=()):
    """Upstream LongMemEval yes/no (its prompts, verbatim) and the qualified Muse grade.
    *upstream_only* (FINAL's LongMemEval-S, 2026-10-28): LongMemEval's own judge only, as the
    field reports it."""
    sys.path.insert(0, str(ROOT / "experiments/lme"))
    from experiments.lme.score import get_anscheck_prompt
    from experiments.z2 import grade as G
    contexts = []
    index = json.loads((Path(answers) / "index.json").read_text())["index"]
    rows = {json.loads(l)["prompt_sha256"]: json.loads(l)
            for l in (Path(answers) / "answers.jsonl").read_text().splitlines() if l.strip()}
    instances = {i["question_id"]: i for i in load_instances()}
    for path in sorted(Path(units).glob("units/*/*.json")):
        unit = json.loads(path.read_text())
        if unit["condition"] in exclude:         # FINAL revision 15: graded in a later pass
            continue
        answer = rows.get(index.get(f"{unit['condition']}|{unit['ask']['id']}"))
        if answer:
            contexts.append((unit, answer))
    import threading
    errors, lock = G.Errors(Path(out) / "grade-errors.json"), threading.Lock()

    def one(item):
        """(key, result), or (key, None) when the judge call failed — retried next run, and after
        MAX_ERRORS failures recorded "unjudged" (never a grade) so the run finishes."""
        unit, answer = item
        key = f"{unit['condition']}|{unit['ask']['id']}"
        if answer["finish"] != "complete":
            return key, dict(status="ungraded", reason=f"answer {answer['finish']}")
        a, inst = unit["ask"], instances[unit["ask"]["id"]]
        try:
            upstream = ask_text(get_anscheck_prompt(a["type"], a["question"], a["answer"], answer["text"],
                                                    abstention=a["abstention"]))
        except Exception as exc:                  # noqa: BLE001 — this answer only
            with lock:
                errors.failed(key, exc)
                if errors.given_up(key):
                    return key, dict(status="unjudged", reason=errors.counts[key]["last"], type=a["type"],
                                     abstention=a["abstention"])
            return key, None
        marked = [dict(turn=None, role=t["role"], text=t["content"]) for s in inst["haystack_sessions"] for t in s
                  if t.get("has_answer")]
        body = dict(QUESTION=a["question"], REQUIRED=[str(a["answer"])], SOURCES=marked, SUPERSEDED=[],
                    EXPECT_ABSTENTION=a["abstention"], ANSWER=answer["text"])
        rich = {} if upstream_only else ask(G.GRADE_SYSTEM, json.dumps(body, ensure_ascii=False)) or {}
        return key, dict(status="graded", upstream=_yes(upstream), grade=rich.get("grade"), score=rich.get("score"),
                         type=a["type"], abstention=a["abstention"], evidence_decay=unit.get("evidence_decay"))

    # answers side by side (one at a time, S12's ~2,500 grades were ~10 hours); every call is durable
    from concurrent.futures import ThreadPoolExecutor
    Path(out).mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=G.CLAIM_WORKERS) as pool:
        graded = list(pool.map(one, contexts))
    results = {k: r for k, r in graded if r is not None}
    pending = sum(r is None for _, r in graded)
    if pending:
        print(f"WARNING: {pending} judge calls failed; left for the next run", flush=True)
    (Path(out) / "oracle-grades.json").write_text(json.dumps(results, indent=1) + "\n")
    (Path(out) / "oracle-report.json").write_text(json.dumps(report(results), indent=1) + "\n")
    (Path(out) / "status.json").write_text(json.dumps(dict(pending=pending, finished=not pending)) + "\n")
    return results, pending


def _yes(text):
    """The upstream prompt asks for a bare yes/no: the first yes/no word decides; None if neither."""
    import re
    found = re.search(r"\b(yes|no)\b", (text or "").strip().lower())
    return None if not found else found.group(1) == "yes"


def text_caller(calls, generate, meta, session):
    """A durable plain-text judge call (the upstream prompt is not JSON)."""
    import uuid as _uuid
    from experiments.z2 import grade as G
    from experiments.z2 import ledger as L
    from experiments.z2 import ledger_merge as M

    def ask_text(prompt):
        identity = L.sha256(json.dumps(dict(policy=M.CALL_POLICY, kind="upstream", meta=meta,
                                            prompt=L.sha256(prompt)), sort_keys=True))

        def run():
            result = generate([{"role": "user", "content": prompt}], temperature=0, max_output_tokens=G.OUTPUT_TOKENS,
                              session_id=session)
            return result.text, result.usage
        return calls.get(identity, run)["text"]
    return ask_text


def report(results):
    import collections
    table = collections.defaultdict(lambda: collections.Counter())
    for key, r in results.items():
        cond = key.split("|", 1)[0]
        bucket = "abstention" if r.get("abstention") else r.get("type")
        c = table[(cond, bucket)]
        c["n"] += 1
        if r.get("status") != "graded":
            c["ungraded"] += 1
            continue
        c["upstream_yes"] += r["upstream"] is True
        c["upstream_spoken"] += r["upstream"] is not None
        c[f"grade_{r.get('grade')}"] += 1
    return {f"{c}|{b}": dict(v, upstream_accuracy=round(v["upstream_yes"] / v["upstream_spoken"], 3)
                             if v["upstream_spoken"] else None) for (c, b), v in sorted(table.items())}


def worker_argv(argv, k, n):
    """Worker k of n's command line: the same run, database <database>_k, --shard k/n."""
    out = []
    skip = False
    for j, a in enumerate(argv):
        if skip:
            skip = False
            continue
        if a == "--workers":
            skip = True
            continue
        out.append(f"{a}_{k}" if j and argv[j - 1] == "--database" else a)
    return out + ["--shard", f"{k}/{n}"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run")
    r.add_argument("--database", required=True)
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--limit", type=int)
    r.add_argument("--only", nargs="*")
    r.add_argument("--dataset", choices=sorted(DATASETS), default="oracle")
    r.add_argument("--slice", type=Path, help="a pinned slice (experiments/lme/final_slice.json): its question_ids")
    r.add_argument("--rescue-read", action="store_true",
                   help="also read full ICE with the reranker rescue, bar off (R10)")
    r.add_argument("--workers", type=int, default=1,
                   help="questions side by side, each worker its own database <database>_<i> (2026-10-28: "
                        "one at a time, S12's background calls never overlapped and the GPU sat idle)")
    r.add_argument("--shard", help="i/n: this worker's share (set by --workers)")
    g = sub.add_parser("grade")
    g.add_argument("--dataset", choices=sorted(DATASETS), default="oracle")
    g.add_argument("--judge", default="muse", help="judge role")
    g.add_argument("--units", type=Path, required=True)
    g.add_argument("--answers", type=Path, required=True)
    g.add_argument("--out", type=Path, required=True)
    g.add_argument("--upstream-only", action="store_true", help="LongMemEval's own judge only (FINAL)")
    g.add_argument("--exclude-conditions", default="",
                   help="conditions not graded in this pass (FINAL revision 15); a later pass grades the rest")
    args = parser.parse_args()
    select_dataset(args.dataset)
    global RESCUE_READ
    RESCUE_READ = getattr(args, "rescue_read", False)
    if getattr(args, "slice", None):
        args.only = json.loads(args.slice.read_text())["question_ids"]
    from scripts.z1.private_logs import under_logs
    out = Path(os.path.abspath(args.out))
    if not under_logs(out):
        raise ValueError("oracle outputs are private: keep them under logs/")
    if args.command == "grade":
        from experiments.lme.cloud_provider import load_selected_env
        from experiments.z2 import ledger_merge as M
        from experiments.z2.grade import judge_caller
        from experiments.z2.profiles import generator, metadata
        load_selected_env()
        writer = M.one_writer(out)  # noqa: F841 — held until exit; before Calls reads the saved calls
        calls = M.Calls(out / "oracle-grade-raw.jsonl")
        ask = judge_caller(calls, generator(args.judge).generate, metadata(args.judge), "lme-oracle", role=args.judge)
        ask_text = text_caller(calls, generator(args.judge).generate, metadata(args.judge), "ice-z2-lme-oracle-upstream")
        _, pending = grade_oracle(args.units, args.answers, out, ask=ask, ask_text=ask_text,
                                  upstream_only=args.upstream_only,
                                  exclude=tuple(c for c in args.exclude_conditions.split(",") if c))
        return 3 if pending else 0
    if args.workers > 1 and not args.shard:
        import signal
        import subprocess
        children = [subprocess.Popen([sys.executable, *worker_argv(sys.argv, k, args.workers)])
                    for k in range(args.workers)]

        def stop(signum, _frame):
            # a stop reaches every worker (the runner stops this process only; 2026-10-28 the
            # workers ran on after it); each leaves its unfinished question to be redone
            for c in children:
                if c.poll() is None:
                    c.send_signal(signum)
        signal.signal(signal.SIGINT, stop)
        signal.signal(signal.SIGTERM, stop)
        return max(c.wait() for c in children)
    shard = tuple(int(x) for x in args.shard.split("/")) if args.shard else None
    if os.environ.get("ICE_TEST_DATABASE") != args.database:
        from experiments.z2.profile_write_path import create_database
        from sqlalchemy.engine import make_url
        from src.api.config import settings as live
        try:
            url = create_database(args.database)
        except RuntimeError:                         # exists: reuse (each question wipes it)
            url = make_url(live.database_url).set(database=args.database).render_as_string(hide_password=False)
        os.execve(sys.executable, [sys.executable, *sys.argv],
                  dict(os.environ, DATABASE_URL=url, ICE_TEST_DATABASE=args.database))
    out.mkdir(parents=True, exist_ok=True)
    failures = run(out, limit=args.limit, only=args.only, shard=shard)
    print(json.dumps(dict(failures=len(failures))))
    return 3 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
