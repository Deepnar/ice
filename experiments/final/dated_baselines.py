"""Plain vector search and long context with the dates ICE's pieces carry (maintainer 2026-12-03; post-FINAL,
exploratory; pre-registration revision 33).

FINAL's baselines label a piece "[User, turn N]"; ICE's pieces also open with when the turn was recorded. People say
"last Friday", so a piece without that day cannot answer "when". This rebuilds the baselines' prompts from FINAL's
saved reads with the SAME stamp in front of every piece — the label and replay-clock time ICE's own saved prompts show
for that history — and the stamp counted in the same token budget. No model, no GPU, no database.

  bare_dated         plain vector search, FINAL's own budget, its saved ranking
  bare_dated_b2000   the same ranking cut at 2,000 tokens
  bare_b2000         LoCoMo only: the same cut without stamps (LSREP has it: vector_2k.py, revision 29)
  long_dated         long context: the newest 256K tokens, stamped (LSREP and LoCoMo; LongMemEval's own full-context
                     condition already dates every session)

Proved on every question before its unit is written: the undated prompt rebuilt here equals FINAL's saved prompt byte
for byte, and every stamp in ICE's saved prompts equals the one used here.

    dated_baselines.py --history S1 | LOCOMO-conv-26 | LME
writes logs/final-run-main/local-read-dated-<history>/ (LME: lme-dated/)
"""
import argparse
import collections
import functools
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final.vector_2k import cut, messages_of  # noqa: E402
from experiments.v3_repair.bare_vector import Chunk  # noqa: E402

RUN = ROOT / "logs/final-run-main"
BUDGET_2K = 2_000
ICE_STAMP = re.compile(r"\[([a-z; ]+): ([^\]]{8,40})\] \[Verified conversation order: (\d+);")


def when(value):
    from src.memory.time_format import format_time
    t = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    return format_time(t if t.tzinfo else t.replace(tzinfo=timezone.utc))


def stamps(clock_times, ice_prompts):
    """{turn: "[label: time] "} — the label ICE's prompts use for this history (one label, or nothing is built), and
    every stamp ICE showed checked against the replay clock (clock.table: a synthetic or LoCoMo history's own dates;
    a private history's declared clock, whose days are the replay's and not real ones)."""
    labels, shown = set(), {}
    for text in ice_prompts:
        for label, time, turn in ICE_STAMP.findall(text):
            labels.add(label)
            shown[int(turn)] = time
    times = {turn: when(v) for turn, v in enumerate(clock_times, 1)}
    wrong = [t for t, v in shown.items() if times.get(t) != v]
    if len(labels) != 1 or wrong or not shown:
        raise SystemExit(f"stamps: labels {sorted(labels)}, {len(shown)} shown by ICE, {len(wrong)} not the replay clock's")
    label = labels.pop()
    return {t: f"[{label}: {v}] " for t, v in times.items()}


@dataclass(frozen=True)
class Stamped(Chunk):
    stamp: str = ""

    def render(self):
        return self.stamp + super().render()


def stamp_pieces(pieces, stamp, count):
    """Saved pieces (text "[User, turn N] ...") with the stamp in front, costed again."""
    out = []
    for p in pieces:
        text = stamp[p["turn"]] + p["text"]
        out.append(dict(p, text=text, tokens=count(text)))
    return out


def stage_of(messages, budget, chosen, count):
    return dict(prompt_messages=messages, retrieval_budget=budget, selected=chosen,
                selected_tokens=sum(p["tokens"] for p in chosen), prompt_tokens=sum(count(m["content"]) for m in messages))


def vector_stages(recent, saved, question, stamp, count, *, undated_2k):
    """{condition: stage} from FINAL's saved bare_vector stage, its undated prompt rebuilt first."""
    pieces, budget = saved["selected"], saved["retrieval_budget"]
    scores = [p["score"] for p in pieces]
    if scores != sorted(scores, reverse=True):
        raise SystemExit("FINAL's saved pieces are not in score order")
    if messages_of(recent, pieces, question) != saved["prompt_messages"]:
        raise SystemExit("FINAL's vector prompt not rebuilt from its saved pieces")
    dated = stamp_pieces(pieces, stamp, count)
    made = {"bare_dated": (cut(dated, budget), budget), "bare_dated_b2000": (cut(dated, min(BUDGET_2K, budget)), BUDGET_2K)}
    if undated_2k:
        made["bare_b2000"] = (cut(pieces, min(BUDGET_2K, budget)), BUDGET_2K)
    return {c: stage_of(messages_of(recent, chosen, question), b, chosen, count) for c, (chosen, b) in made.items()}


def build(history, source=None, controls=False):
    """*source*: a read folder other than FINAL's own (revision 38's four points: local-read-4p-<history>).
    *controls* (maintainer 2026-12-08): the asks this build otherwise leaves out — the no-memory controls and the
    everyday asks, which ICE was given and plain vector search was not — vector conditions only (no long context: not
    asked for, and ~256K tokens a prompt), into local-read-dated-ctl-<history>. The stamps are the same ones (every turn's
    from the replay clock, checked against ICE's prompts of the questions)."""
    from experiments.z2 import read_passes as R
    from experiments.z2.ledger import load_history
    from src.memory import tokens
    count = functools.lru_cache(maxsize=200_000)(tokens.count)
    src = RUN / (source or f"local-read-{history}")
    out = RUN / src.name.replace("local-read-", "local-read-dated-ctl-" if controls else "local-read-dated-", 1)
    keep = ("control", "everyday") if controls else ("question",)
    originals = load_history(history)
    from experiments.z2 import clock
    clock_times = clock.table(history, originals)["turn_times"]
    units = lambda cond, kinds=keep: [u for u in (json.loads(p.read_text()) for p in sorted((src / "units" / cond).glob("*.json")))
                                      if u["ask"].get("kind", "question") in kinds]
    ice = ("\n".join(m["content"] for m in u["stage"]["prompt_messages"]) for u in units("full_default", ("question",)))
    stamp = stamps(clock_times, ice)
    recents = {u["ask"]["id"]: u for u in units("recent_only")}
    tallies, locomo = collections.defaultdict(list), history.startswith("LOCOMO")

    def write(condition, base, stage):
        R.write_unit(R.unit_path(out, condition, base["ask"]["id"]), dict(
            policy=R.POLICY, history=history, condition=condition, ask=base["ask"], checkpoint=base["checkpoint"],
            question_time=base["question_time"], decay_overlay="none", stage=stage))
        tallies[condition].append(stage["prompt_tokens"])

    for u in units("bare_vector"):
        recent = recents[u["ask"]["id"]]["stage"]
        for condition, stage in vector_stages(recent, u["stage"], u["ask"]["question"], stamp, count, undated_2k=locomo).items():
            write(condition, u, stage)

    if controls:
        return finish(out, history, tallies, stamps_checked=len(stamp))
    from experiments.v3_repair import bare_vector as B
    plain = B.chunk_turns
    dated = lambda turns, words: [Stamped(c.turn, c.role, c.start, c.end, c.text, stamp[c.turn]) for c in plain(turns, words)]
    saved, by_checkpoint = {u["ask"]["id"]: u for u in units("long_context")}, collections.defaultdict(list)
    for ask, u in saved.items():
        by_checkpoint[u["checkpoint"]].append(ask)
    for checkpoint, asks in sorted(by_checkpoint.items()):
        every = {a: r["stage"] for a, r in recents.items() if r["checkpoint"] == checkpoint}
        # FINAL's shared start was set by every question of the checkpoint, controls included
        controls = [json.loads(p.read_text()) for p in sorted((src / "units/recent_only").glob("*.json"))]
        every.update({u["ask"]["id"]: u["stage"] for u in controls if u["checkpoint"] == checkpoint})
        has_long = {u["ask"]["id"] for u in (json.loads(p.read_text()) for p in (src / "units/long_context").glob("*.json"))}
        every = {a: s for a, s in every.items() if a in has_long}
        again = R.long_context_stages(history, checkpoint, every, originals, count)
        for a in asks:
            if again[a]["prompt_messages"] != saved[a]["stage"]["prompt_messages"]:
                raise SystemExit(f"{a}: FINAL's long-context prompt not rebuilt")
        with patch.object(B, "chunk_turns", dated):
            stages = R.long_context_stages(history, checkpoint, every, originals, count)
        for a in asks:
            stage = dict(stages[a], cache_session=f"ice-final-long-dated-{history}-{checkpoint}")
            write("long_dated", saved[a], stage)
    return finish(out, history, tallies, stamps_checked=len(stamp))


def build_lme():
    """LongMemEval's plain vector search (its full-context and oracle settings already date every session)."""
    from experiments.z2 import oracle as O
    from experiments.z2 import read_passes as R
    from src.memory import tokens
    O.select_dataset("s")
    src, out = RUN / "local-lmes", RUN / "lme-dated"
    load = lambda cond: {u["ask"]["id"]: u for u in (json.loads(p.read_text()) for p in sorted((src / "units" / cond).glob("*.json")))}
    recents, vector, full = load("recent_only"), load("bare_vector"), load("full")
    tallies = collections.defaultdict(list)
    for inst in O.load_instances():
        ask = inst["question_id"]
        if ask not in vector:
            continue
        plan = O.layout(inst)
        chunks, stamp, number = {}, {}, 0
        for s in plan["sessions"]:
            for row in plan["conversations"][s["slug"]]:
                number += 1
                stamp[number] = f"[source recorded: {when(row['timestamp'])}] "
                for role, text in (("user", row["prompt"]), ("assistant", row["response"])):
                    if text.strip():
                        chunks[(number, role)] = Chunk(number, role, 0, len(text), text)
        # ICE's own stamps on this question: every one must be a time this replay gave a turn
        times = {v for v in stamp.values()}
        for label, time, _ in ICE_STAMP.findall("\n".join(m["content"] for m in full[ask]["stage"]["prompt_messages"])):
            if f"[{label}: {time}] " not in times:
                raise SystemExit(f"{ask}: ICE showed {label}: {time}, which is no turn's time here")
        saved = vector[ask]["stage"]
        pieces = []
        for p in saved["selected"]:
            text = chunks[(p["turn"], p["role"])].render()
            pieces.append(dict(p, text=text, tokens=tokens.count(text)))
        for condition, stage in vector_stages(recents[ask]["stage"], dict(saved, selected=pieces), inst["question"], stamp,
                                              tokens.count, undated_2k=True).items():
            R.write_unit(R.unit_path(out, condition, ask), dict(vector[ask], condition=condition, stage=stage))
            tallies[condition].append(stage["prompt_tokens"])
    return finish(out, "LME", tallies, stamps_checked=None)


TIME_CONDITIONS = ("bare_dated", "bare_dated_b2000", "bare_b2000")


def time_only(history):
    """The time questions' vector units of a built history, copied apart: the part of the run that says most per dollar
    (a few dollars of the plan before its week resets); the full run starts from these answers (seed)."""
    src = RUN / ("lme-dated" if history == "LME" else f"local-read-dated-{history}")
    out, n = RUN / f"local-read-dated-time-{history}", 0
    for path in sorted((src / "units").glob("*/*.json")):
        unit = json.loads(path.read_text())
        if unit["condition"] in TIME_CONDITIONS and "temporal" in str(unit["ask"].get("type")):
            target = out / "units" / unit["condition"] / path.name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(path.read_text())
            n += 1
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(dict(history=history, units=n), indent=1) + "\n")
    return dict(history=history, units=n)


def seed(history):
    """The full run's answers folder starts with the time questions' answers (same prompts, same answerer): never paid twice."""
    done, full = RUN / f"cloud-dated-time-answers-{history}", RUN / f"cloud-dated-answers-{history}"
    full.mkdir(parents=True, exist_ok=True)
    n = 0
    if (done / "answers.jsonl").exists() and not (full / "answers.jsonl").exists():
        text = (done / "answers.jsonl").read_text()
        (full / "answers.jsonl").write_text(text)
        n = len(text.splitlines())
    (RUN / f"dated-seed-{history}.json").write_text(json.dumps(dict(history=history, answers=n)) + "\n")
    return dict(history=history, seeded=n)


def finish(out, history, tallies, stamps_checked):
    report = dict(history=history, questions={c: len(v) for c, v in tallies.items()}, stamps_checked=stamps_checked,
                  mean_prompt_tokens={c: round(sum(v) / len(v)) for c, v in tallies.items()},
                  total_prompt_tokens={c: sum(v) for c, v in tallies.items()})
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--history", required=True)
    parser.add_argument("--time", action="store_true", help="copy the time questions' vector units apart")
    parser.add_argument("--seed", action="store_true", help="start the full run from the time questions' answers")
    parser.add_argument("--source", help="a read folder other than FINAL's (revision 38: local-read-4p-<history>)")
    parser.add_argument("--controls", action="store_true",
                        help="the control and everyday asks, vector only -> local-read-dated-ctl-<history>")
    args = parser.parse_args()
    history = args.history
    print(json.dumps(time_only(history) if args.time else seed(history) if args.seed else
                     build_lme() if history == "LME" else build(history, args.source, args.controls)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
