"""FINAL long-run driver (FINAL_experiments.md §2.1; Z3 D13): every FINAL history behind one
resumable command, on Z2's runner (meter, retries, lock, clean stop, resume).

ALL LOCAL FIRST, THEN ALL CLOUD (Z3 D13) — each stage key starts with its phase:
  prep-*    local: synthetic derived files, B's FINAL asks, BEAM export, synthetic generation
            (local models); waits for the private histories' asks (their question chain runs in
            Z2's cloud block, with the maintainer's review)
  local-*   per history: replay, the audit inventory of the final store (B, S9 — before any
            read pass restores a checkpoint into that database), read passes; the
            LongMemEval-S slice; the memory systems' ingestion
  cloud-*   answers (Muse 1.2) for every read context
  audit-*   the background-content audit of B and S9 (Muse 1.3 + DeepSeek second opinion)
  grade-*   Muse 1.3 grading: our histories by the LSREP measures (pre-registration r2 §2), each
            public benchmark by its own norm — BEAM nuggets, LoCoMo Mem0's protocol (J, F1,
            BLEU-1), LongMemEval-S its own judge
  subset-*  the cloud-answerer subset (a non-Meta answerer), graded by Muse 1.3
  crossjudge-*  the cross-family judge (CROSS_JUDGE, picked at the time; waits until set):
            verdicts on the subset contexts' Muse 1.2 answers and non-Meta answers — measures
            the judge's family leniency
  upper-*   the full-history upper bound on BEAM's 500K tier: whole conversations, answered by
            Muse 1.2 within its own 1,048,576-token window
LoCoMo and the three memory systems (Graphiti, Mem0, A-Mem; on LoCoMo only) run through the
same phases.

    uv run --no-sync python experiments/final/run_final.py run                    # everything, in order
    uv run --no-sync python experiments/final/run_final.py run --only <keys>      # some stages
    uv run --no-sync python experiments/final/run_final.py status --watch         # the meter
"""

import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.z2 import meta_route  # noqa: E402
from experiments.z2 import run_z2 as Z  # noqa: E402
from experiments.z2.bg_audit import judge_workers  # noqa: E402
from experiments.z2.histories import BEAM, HISTORIES, LOCOMO, REAL, SYNTHETIC  # noqa: E402

PRIVATE = ["B", "A", "SW", "LAP", "ICE2"]  # D dropped 2026-10-28: the v3 hyper-parameter tuning history; ICE2 added 2026-10-31
AUDITED = ("B", "S9")                       # fidelity audit (pre-registration r2 §4)
SUBSET = ("S9", "B", "S5")                  # experiments/final/cloud_subset.py HISTORIES
SUBSET_ANSWERER = "cloud:luna"              # GPT-6 Luna, a non-Meta family (pre-registration revision 20)
# The cross-family judge (Z3 D13; pre-registration revision 20): Claude Haiku 5.5 on the cloud, a
# family neither answerer belongs to. Deliberately NOT qualified on ICE's planted controls (maintainer,
# 2026-11-30): the second judge is meant to be independent of the instrument it cross-checks.
CROSS_JUDGE = "haiku"
MEMORY_SYSTEMS = ("graphiti", "mem0", "amem")    # on LoCoMo only — the benchmark all three report on
# Which conditions are ANSWERED per kind of data (maintainer, 2026-10-28). recent_only is read
# everywhere — it is the prompt frame bare vector and long context are built in — but on the
# public benchmarks it is not answered: each benchmark runs the way its own field runs it.
BEAM_ANSWERED = ("full_default", "bare_vector", "long_context")
LOCOMO_ANSWERED = ("full_default", "full_b2000", "bare_vector", "long_context",
                   "recent_only:control")     # the no-memory answer, for the controls only (revision 5: NMH)
LMES_ANSWERED = ("full", "bare_vector", "full_context", "all_evidence")    # oracle.py's ICE is `full`
# Revision 15 (maintainer, 2026-11-14): the cloud work runs in tiers — (1) the main results, answers
# then grades; (2) the long/full-context special cases, answered and graded at the end of FINAL;
# (3) Z4; (4) the second-model checks (the cloud-answerer subset, the cross-family judge). These
# conditions are tier 2: their answers go into the same folders later, and a second grading pass
# scores only them. Nothing is dropped; only the order changes.
SPECIAL = ("long_context", "full_context", "all_evidence")


def main_of(conditions):
    return tuple(c for c in conditions if c.split(":")[0] not in SPECIAL)


def special_of(conditions):
    return tuple(c for c in conditions if c.split(":")[0] in SPECIAL)
# Pre-registration §6 (maintainer, 2026-10-28): the answerer itself, Muse 1.2, within its own
# 1,048,576-token window — one model answers every condition. Set to None to make the stages wait.
UPPER_BOUND = dict(answerer="muse12", window=1_048_576)
# BEAM after the 2026-10-28 trim (experiments/beam/select.py): 128K tier (20) and 500K tier (5). Full
# history only on the 500K tier: the 128K conversations (≤ 225K tokens) already fit long context's
# 256K window whole, so there long context IS full history.
BEAM_TIERS = tuple(t for t in ("100K", "500K", "1M") if any(k.startswith(f"BEAM-{t}-") for k in BEAM))
UPPER_TIERS = ("500K",)
# The parts test (switch one part off / add parts one by one) on S9 only — B's run dropped 2026-10-28
PRESET = {"S9": "final_main+final_ablation+final_buildup",                        # D5 + D10
          "S4": "final_main+final_decay"}            # decay on the longest history (Z2 F18, Z3 D14)
PRESET.update({k: "final_locomo" for k in LOCOMO})                               # prereg r2 §4
REPLAY_SECONDS = {"B": 35.0, "S3": 120.0}          # per pair; long pastes are slower (Z2's C ran ~160 s)


def safe(key):
    return re.sub(r"[^a-z0-9]+", "_", key.lower()).strip("_")


class FinalReplay(Z.Replay):
    def __init__(self, history, limit=None, repeat=""):
        h = HISTORIES[history]
        super().__init__(history, h.turns, REPLAY_SECONDS.get(history, 35.0), limit)
        self.repeat = repeat
        self.key, self.title = f"local-replay-{history}{repeat}", f"replay {history}{repeat}"

    def database(self, ctx):
        return f"ice_final_{safe(ctx.name)}_{safe(self.history + self.repeat)}"

    def missing(self, ctx):
        path = HISTORIES[self.history].path("originals")
        return [] if path.exists() else [str(Z._rel(path))]


class FinalRead(Z.Stage):
    """Read passes of one history under its condition preset (experiments/z2/read_passes.py)."""

    def __init__(self, history, asks, replay, preset=None):
        repeat = getattr(replay, "repeat", "")
        super().__init__(key=f"local-read-{history}{repeat}", title=f"read passes {history}{repeat}",
                         needs=(replay.key,), unit="contexts", estimate=6.0)
        self.history, self.asks = history, Path(asks)
        self.preset = preset or PRESET.get(history, "final_main")
        self.replay = replay

    def out(self, ctx):
        return ctx.dir / self.key

    def missing(self, ctx):
        return [] if self.asks.exists() else [str(Z._rel(self.asks))]

    SLICE_ASKS = 10

    def asks_for(self, ctx):
        """The asks to read. In a --limit slice, questions are asked at the end of the history, past
        the replayed turns, so none would be read (the GPU day's LoCoMo trial, 2026-10-30): the first
        SLICE_ASKS questions are asked at the slice's last checkpoint instead, against a store holding
        only turns up to it (a trial of the read path, not a result)."""
        if not ctx.state.get("limit") or not self.asks.exists():
            return self.asks
        cps = sorted(int(p.stem.removeprefix("cp-")) for p in (self.replay.out(ctx) / "checkpoints").glob("cp-*.sql"))
        if not cps:
            return self.asks
        path = self.out(ctx).with_name(self.out(ctx).name + "-slice-asks.json")
        if not path.exists():
            asks = [dict(a, checkpoint_turn=cps[-1], slice_trial=True)
                    for a in json.loads(self.asks.read_text()) if a.get("kind", "question") == "question"][:self.SLICE_ASKS]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(asks, indent=1) + "\n")
        return path

    def _progress(self, ctx):
        from experiments.z2 import read_passes as R
        asks = self.asks_for(ctx)
        if not asks.exists():
            return 0, 0
        return R.progress(self.out(ctx), asks, R.select_conditions(self.preset))

    def total(self, ctx):
        return self._progress(ctx)[1]

    def done(self, ctx):
        return self._progress(ctx)[0]

    def complete(self, ctx):
        failures = self.out(ctx) / "failures.json"
        total = self.total(ctx)
        return bool(total) and self.done(ctx) >= total and failures.exists() and not json.loads(failures.read_text())

    def run(self, ctx):
        replay = self.replay
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            cmd = [sys.executable, "experiments/z2/read_passes.py", "--history", self.history,
                   "--database", replay.database(ctx), "--replay", str(replay.out(ctx).relative_to(ROOT)),
                   "--asks", str(Z._rel(self.asks_for(ctx))), "--out", str(self.out(ctx).relative_to(ROOT)),
                   "--conditions", self.preset]
            return ctx.run_child(cmd, log_path), Z._tail(log_path)

        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


def answers(history, planned, repeat="", conditions=None):
    return Z.Answers(history, key=f"cloud-answers-{history}{repeat}", title=f"answers {history}{repeat}",
                     units_key=f"local-read-{history}{repeat}", needs=(f"local-read-{history}{repeat}",),
                     planned=planned, conditions=conditions)


class FinalAnswers(Z.Answers):
    """One tier's answers (revision 15). The main and special stages of a dataset answer into ONE
    folder (*out_key*), so its grader sees every answer; each stage keeps its own finished mark
    (status-<key>.json), since answers.py's status.json speaks only for the last pass."""

    def __init__(self, history, *, out_key=None, **kwargs):
        super().__init__(history, **kwargs)
        self.out_key = out_key

    def out(self, ctx):
        return ctx.dir / (self.out_key or self.key)

    def mark(self, ctx):
        return self.out(ctx) / f"status-{self.key}.json"

    def complete(self, ctx):
        mark = self.mark(ctx)
        return mark.exists() and json.loads(mark.read_text()).get("finished") is True

    def run(self, ctx):
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            status = self.out(ctx) / "status.json"
            status.unlink(missing_ok=True)
            cmd = [sys.executable, "experiments/z2/answers.py", "--units", str(self.units(ctx).relative_to(ROOT)),
                   "--out", str(self.out(ctx).relative_to(ROOT)), "--answerer", self.answerer] \
                + (["--conditions", ",".join(self.conditions)] if self.conditions else [])
            rc = ctx.run_child(cmd, log_path)
            if rc == 0 and status.exists() and json.loads(status.read_text()).get("finished") is True:
                self.mark(ctx).write_text(status.read_text())
            return rc, Z._tail(log_path)

        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


def tiered_answers(history, planned, conditions, *, tier, units_key=None, needs=None):
    """The main (tier 1) or special (tier 2) answer stage of one history; both write cloud-answers-<history>."""
    folder = f"cloud-answers-{history}"
    picked = main_of(conditions) if tier == "main" else special_of(conditions)
    key = folder if tier == "main" else f"{folder}-special"
    return FinalAnswers(history, key=key, out_key=folder, title=f"answers {history}" + ("" if tier == "main" else " (special)"),
                        units_key=units_key or f"local-read-{history}", needs=needs or (units_key or f"local-read-{history}",),
                        planned=max(1, round(planned * len(picked) / max(1, len(conditions)))), conditions=picked)


def references(history):
    """grade.py / bg_audit.py arguments naming one history's questions, ledger and changes."""
    rel = lambda path: str(Z._rel(path))
    if history in SYNTHETIC:
        plans = ROOT / "experiments/synth/plans"
        return dict(questions=["--occurrences", rel(plans / f"{history}.final-occurrences.json")],
                    ledger=["--ledger", rel(plans / f"{history}.ledger.json")])
    if history == "B":
        return dict(questions=["--questions", "logs/z2-questions-final"],
                    ledger=["--ledger", "logs/z2-ledger-detail-2026-10-18-r2/B/ledger.json",
                            "--changes", "logs/z2-questions-final/B/changes.json"])
    return dict(questions=["--questions", "logs/final-questions"],
                # the detail-pass ledger the questions were written from (private_chain.sh; the
                # registry's HISTORIES[h].ledger) — `final-ledger-detail/` was never written (2026-11-15)
                ledger=["--ledger", f"logs/final-questions/{history}/ledger.json",
                        "--changes", f"logs/final-questions/{history}/changes.json"])


class Inventory(Z.Stage):
    """The audit inventory of a replay's final store, frozen locally (bg_audit --inventory-only)
    before the read passes restore checkpoints into the same database."""

    def __init__(self, history, replay):
        super().__init__(key=f"local-inventory-{history}", title=f"audit inventory {history}", unit="files",
                         needs=(replay.key,))
        self.history, self.replay = history, replay

    def frozen(self, ctx):
        return ctx.dir / f"audit-{self.history}" / "items.json"

    def total(self, ctx):
        return 1

    def done(self, ctx):
        return int(self.frozen(ctx).exists())

    def complete(self, ctx):
        return self.frozen(ctx).exists()

    def run(self, ctx):
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            cmd = [sys.executable, "experiments/z2/bg_audit.py", "--history", self.history,
                   "--database", self.replay.database(ctx), "--replay", str(self.replay.out(ctx).relative_to(ROOT)),
                   *references(self.history)["ledger"], "--out", str(Z._rel(ctx.dir / f"audit-{self.history}")),
                   "--inventory-only"]
            return ctx.run_child(cmd, log_path), Z._tail(log_path)

        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


class FinalAudit(Z.Audit):
    """Cloud judging of the frozen inventory (bg_audit.py; the database is not read again)."""

    def __init__(self, history, replay):
        super().__init__(history)
        self.key, self.title = f"audit-{history}", f"background audit {history}"
        self.needs, self.replay = (f"local-inventory-{history}",), replay

    def missing(self, ctx):
        return []

    def run(self, ctx):
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            (self.out(ctx) / "status.json").unlink(missing_ok=True)
            cmd = [sys.executable, "experiments/z2/bg_audit.py", "--history", self.history,
                   "--database", self.replay.database(ctx), "--replay", str(self.replay.out(ctx).relative_to(ROOT)),
                   *references(self.history)["ledger"], "--out", str(self.out(ctx).relative_to(ROOT))]
            return ctx.run_child(cmd, log_path), Z._tail(log_path)

        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


class Group(Z.Stage):
    """Several stages shown as one meter line, run in order (the 40 BEAM conversations)."""

    def __init__(self, key, title, members, unit, needs=()):
        super().__init__(key=key, title=title, unit=unit, needs=tuple(needs),
                         estimate=members[0].estimate if members else 0.0)
        self.members = members
        for m in members:                        # a grade member plans only once the group's inputs are in
            if isinstance(m, FinalGrade):
                m.group_needs = self.needs

    def total(self, ctx):
        return sum(m.total(ctx) for m in self.members)

    def done(self, ctx):
        return sum(m.done(ctx) for m in self.members)

    def complete(self, ctx):
        return all(m.complete(ctx) for m in self.members)

    def missing(self, ctx):
        return [x for m in self.members for x in m.missing(ctx)]

    def rate(self, ctx):
        rates = [r for r in (m.rate(ctx) for m in self.members) if r]
        return sorted(rates)[len(rates) // 2] if rates else None

    def run(self, ctx):
        for m in self.members:
            if m.complete(ctx):
                continue
            if ctx.stopping:
                raise Z.Stop()
            outcome = m.run(ctx)
            if outcome != "done":
                return outcome
        return "done"


class Once(Z.Stage):
    """A quick local preparation step, complete when its outputs exist."""

    def __init__(self, key, title, outputs, action, inputs=()):
        super().__init__(key=key, title=title, unit="files")
        self.outputs, self.action, self.inputs = [Path(o) for o in outputs], action, [Path(i) for i in inputs]

    def total(self, ctx):
        return len(self.outputs)

    def done(self, ctx):
        return sum(o.exists() for o in self.outputs)

    def complete(self, ctx):
        return self.done(ctx) == len(self.outputs)

    def missing(self, ctx):
        return [str(Z._rel(i)) for i in self.inputs if not i.exists()]

    def run(self, ctx):
        try:
            self.action()
        except Exception:
            if ctx.stopping:                     # the stop interrupted the command: stopped, not stuck
                raise Z.Stop() from None
            raise
        if ctx.stopping and not self.complete(ctx):
            raise Z.Stop()
        return "done" if self.complete(ctx) else "stuck"


class ClaimRecheck(Z.Stage):
    """The claim check again for the claims it called invented, each shown its own evidence
    (experiments/final/claim_recheck.py; ROADMAP sca-rerun; post-FINAL). `sample` runs the human
    sample's answers and validates them against the maintainer's labels; a grade folder's stage waits
    until that validation has passed the bar the script fixes."""

    VALIDATION = ROOT / "logs/final-run-main/human-sample/claims-validation.json"

    def __init__(self, key, title, cmd, out, raw, planned, gated=True):
        super().__init__(key=key, title=title, unit="calls", estimate=3.0)
        self.cmd, self.raw, self.planned, self.gated = cmd, [Path(r) for r in raw], planned, gated
        self.out = Path(out) if out else None

    def total(self, ctx):
        return max(1, self.planned())

    def done(self, ctx):
        if self.complete(ctx):
            return self.total(ctx)
        return min(self.total(ctx), sum(sum(1 for line in r.open() if line.strip()) for r in self.raw if r.exists()))

    def complete(self, ctx):
        def finished(path):
            try:
                return json.loads(path.read_text()).get("finished") is True
            except (OSError, ValueError):
                return False
        return all(finished(o) for o in getattr(self, "outputs", None) or [self.out])

    def missing(self, ctx):
        if not self.gated:
            return []
        try:
            passed = json.loads(self.VALIDATION.read_text()).get("passed") is True
        except (OSError, ValueError):
            passed = False
        return [] if passed else [f"{Z._rel(self.VALIDATION)} passed (run --only recheck-claims-sample first)"]

    def rate(self, ctx):
        secs = []
        for r in self.raw:
            if r.exists():
                secs += [json.loads(line).get("seconds") for line in r.read_text().splitlines()[-64:] if line.strip()]
        secs = sorted(s for s in secs if s)
        return secs[len(secs) // 2] / judge_workers() if len(secs) >= 8 else None

    def run(self, ctx):
        log = ctx.dir / f"{self.key}.log"
        attempt = lambda: (ctx.run_child([sys.executable, *self.cmd], log), Z._tail(log))
        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


LOCAL_ANSWERER = "local-nothink:hf.co/ggml-org/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-GGUF:Q4_0"   # thinking off (maintainer)
LOCAL_RUN = tuple(PRIVATE) + ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9")


def local_answer_stages():
    """ICE answered fully locally (maintainer 2026-12-01; post-FINAL, exploratory): ICE's own saved prompts
    (full_default only — the same reads, nothing re-retrieved) answered by Nemotron 3.5 Lightning, thinking
    off, temperature 0 (FINAL's cloud answerer reasoned on every answer — reported beside the result), on this
    machine's Ollama, then graded by the judge of record (Muse 1.3; grades only — ACC, no claim check), so
    ICE with a local answerer sits beside ICE with the cloud answerer on the same questions. Not a system
    comparison: only ICE is answered."""
    import glob
    count = lambda h: len(glob.glob(str(ROOT / f"logs/final-run-main/local-read-{h}/units/full_default/*.json")))
    answers = [Z.Answers(h, key=f"local-ice-answers-{h}", title=f"ICE answered locally {h} (Nemotron)",
                         units_key=f"local-read-{h}", needs=(f"local-read-{h}",), planned=count(h),
                         answerer=LOCAL_ANSWERER, conditions=("full_default",)) for h in LOCAL_RUN]
    grades = [grade_stage(h, judge="muse", answers_dir=f"local-ice-answers-{h}", key=f"grade-local-ice-{h}",
                          verdicts_only=True, replay=False, needs=(f"local-ice-answers-{h}",)) for h in LOCAL_RUN]
    return [Group("local-ice-answers", "ICE answered locally — Nemotron 3.5 Lightning, every LSREP history (GPU)",
                  answers, "answers"),
            Group("grade-local-ice", "grade ICE's local answers — Muse 1.3, grades only (cloud)", grades, "calls",
                  needs=("local-ice-answers",))]


P20_ANSWERER = "local-nothink:hf.co/unsloth/Qwen3.6-35B-A3B-GGUF:UD-IQ4_XS"   # thinking off (maintainer, 13 Dec)
P20_RUN = LOCAL_RUN + tuple(REAL)


def p20_answer_stages():
    """P20 (PAPERS_PENDING): ICE (full_default) and plain vector (bare_vector), FINAL's own saved prompts, answered on
    this machine — the 13 histories the Nemotron run answered (LOCAL_RUN, no S8) plus the six people: 1,555 + 1,619
    prompts per condition. Answerer chosen by the 13 Dec speed test (PROVENANCE 2026-12-13): Qwen3.6 35B-A3B IQ4_XS,
    thinking off, temperature 0, seed 0, FINAL's 49,152 window and 16,000 output cap, on Ollama 0.40.22 (q4_0 KV).
    Keys p20-answers-<history>; ICE_ANSWER_WORKERS on the command sets the answers in flight (every answer's
    metadata records its lanes). FINAL itself answered on the cloud (Muse 1.2, Z3 D13, reasoning on); the local
    qwen3.8:27b of D6c was superseded before FINAL ran. P20 is a second, non-Meta answerer over the same prompts.
    Grading (Muse 1.3) is a separate, later cloud step."""
    import glob
    count = lambda h: sum(len(glob.glob(str(ROOT / f"logs/final-run-main/local-read-{h}/units/{c}/*.json")))
                          for c in ("full_default", "bare_vector"))
    answers = [Z.Answers(h, key=f"p20-answers-{h}", title=f"P20 ICE + vector answered locally {h} (Qwen3.6)",
                         units_key=f"local-read-{h}", needs=(f"local-read-{h}",), planned=count(h),
                         answerer=P20_ANSWERER, conditions=("full_default", "bare_vector")) for h in P20_RUN]
    return answers              # one stage per history, not a Group: --only p20-answers-<h> runs one history


P20_LONG = ("S4", "NOVEL", "STORY", "CIRCUIT", "S9", "STUDENT")      # the histories with prompts refused as too long
P20_FLOOR = 6_000


class P20Refit(Z.Answers):
    """P20's 52 prompts refused because fewer than 8,000 output tokens were left, asked again with a 6,000 floor into
    the same answers folder (maintainer, 15 Dec: "at the end"). Each leaves at least 6,344; P20's answers: p99 2,260
    tokens. Whole prompts, same model and settings; the new row replaces the refusal."""

    def __init__(self, history):
        super().__init__(history, key=f"p20-refit-{history}", title=f"P20 too-long prompts asked again {history} (local GPU)",
                         units_key=f"local-read-{history}", needs=(f"p20-answers-{history}",), planned=0,
                         answerer=P20_ANSWERER, conditions=("full_default", "bare_vector"))

    def out(self, ctx):
        return ctx.dir / f"p20-answers-{self.history}"

    def asked(self, ctx):
        """(prompts ever refused under the larger floor, those still refused)."""
        path, ever, last = self.out(ctx) / "answers.jsonl", set(), {}
        for line in path.read_text().splitlines() if path.exists() else []:
            row = json.loads(line)
            last[row["prompt_sha256"]] = old = row["finish"] == "too_long" and \
                (row["answerer"].get("min_output") or 8_000) > P20_FLOOR
            if old:
                ever.add(row["prompt_sha256"])
        return len(ever), sum(last.values())

    def total(self, ctx):
        return self.asked(ctx)[0]

    def done(self, ctx):
        ever, left = self.asked(ctx)
        return ever - left

    def complete(self, ctx):
        ever, left = self.asked(ctx)
        return ever > 0 and not left

    def run(self, ctx):
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            rc = ctx.run_child([sys.executable, "experiments/z2/answers.py", "--units", str(Z._rel(self.units(ctx))),
                                "--out", str(Z._rel(self.out(ctx))), "--answerer", self.answerer,
                                "--conditions", ",".join(self.conditions), "--min-output", str(P20_FLOOR)], log_path)
            return rc, Z._tail(log_path)
        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


def p20_grade_stages():
    """P20 graded: Muse 1.3, verdicts only (right or wrong per question; ~$4), as ICE's Nemotron answers were
    (grade-local-ice). After the too-long prompts are asked again, before vector 30K (maintainer, 15 Dec). The six
    people are graded against FINAL's keys for them (occurrences-union), as their cloud answers were."""
    def refs(h):
        if h not in REAL:
            return None
        return dict(questions=["--occurrences", str(Z._rel(ROOT / f"logs/final-fourpoint/{h}/occurrences-union.json"))],
                    ledger=["--ledger", f"logs/final-questions/{h}/ledger.json", "--changes", f"logs/final-questions/{h}/changes.json"])
    refit = Group("p20-refit", "P20: prompts refused as too long, asked again (local GPU, Qwen3.6)",
                  [P20Refit(h) for h in P20_LONG], "answers", needs=tuple(f"p20-answers-{h}" for h in P20_LONG))
    grades = [grade_stage(h, answers_dir=f"p20-answers-{h}", key=f"grade-p20-{h}", verdicts_only=True, replay=False,
                          needs=(f"p20-answers-{h}",), refs=refs(h)) for h in P20_RUN]
    return [refit, Group("p20-grade", "LATER: P20 (ICE + vector, local answers) graded by Muse 1.3, verdicts only (cloud, Go)",
                         grades, "calls",
                         # from Meta the price ends on 16 Dec: graded without waiting for the 52 asked again (revision 40)
                         needs=(*(() if meta_route.on() else ("p20-refit",)), *(f"p20-answers-{h}" for h in P20_RUN)))]


MINI_RESULT = ROOT / "experiments/final/results/MINI_JUDGE.json"


def mini_judge_test_stages():
    """Revisions 41 and 42: small OpenAI models grade every answer people have graded; the rules pick the judge
    (experiments/final/mini_judge.py; OpenAI free allowance only, a few hundred short calls a round)."""
    class Round(Once):
        def done(self, ctx):
            return int(MINI_RESULT.exists() and str(self.number) in json.loads(MINI_RESULT.read_text()).get("rounds", {}))
    out = []
    for n, what in ((1, "GPT-4o-mini, GPT-4.1-mini"), (2, "GPT-5.4-mini, GPT-5.6-luna, GPT-5.6-terra")):
        stage = Round(f"mini-judge-test-{n}", f"judge test {n}: {what} against the people's grades (OpenAI, free)", [MINI_RESULT],
                      lambda n=n: subprocess.run([sys.executable, "experiments/final/mini_judge.py", str(n)], cwd=ROOT, check=True))
        stage.number = n
        out.append(stage)
    return out


SECOND_SUITES = (("syn", "synthetic", ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9")), ("priv", "the author's", tuple(PRIVATE)),
                 ("six", "six people", tuple(REAL)))           # the order the maintainer set: each suite reported when complete


class SearchUnit(Z.Stage):
    """Would plain vector search close the gap with whole exchanges, windows or a reranker? (search_unit.py; evidence only, local GPU, 2026-12-16)"""

    def __init__(self, history, rerank):
        super().__init__(key=f"search-{'rerank' if rerank else 'unit'}-{history}", unit="pairs" if rerank else "searches",
                         title=f"plain search, {'the 100 nearest reranked' if rerank else 'three kinds of piece'}, {history}",
                         needs=(f"search-unit-{history}",) if rerank else ())
        self.history, self.rerank = history, rerank

    def _read(self, ctx, suffix):
        path = ctx.dir / "search-unit" / f"{self.history}{suffix}.json"
        return json.loads(path.read_text()) if path.exists() else None

    def total(self, ctx):
        return (self._read(ctx, "-pairs") or 0) if self.rerank else 1

    def done(self, ctx):
        return min(len(self._read(ctx, "-scores") or {}), self.total(ctx)) if self.rerank else int(self.complete(ctx))

    def complete(self, ctx):
        rows, last = self._read(ctx, "") or {}, "message, reranked, 2K" if self.rerank else "window, cosine, 2K"
        return bool(rows) and self._read(ctx, "-pairs") is not None and all(last in r for r in rows.values())

    def run(self, ctx):
        log = ctx.dir / f"{self.key}.log"

        def attempt():
            rc = ctx.run_child([sys.executable, "experiments/final/search_unit.py", "--only", self.history, *(["--rerank"] if self.rerank else [])], log)
            return rc, Z._tail(log)
        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


def search_unit_stages():
    from experiments.final import union as U
    return [SearchUnit(h, False) for h in (*U.REAL, *U.PRIVATE, *U.SYNTHETIC)] + [SearchUnit(h, True) for h in (*U.REAL, *U.PRIVATE)]


class PartsRead(FinalRead):
    """ICE's simpler versions read one person's history again, each question once (parts_real.py; evidence only, local GPU, 2026-12-17)."""

    def __init__(self, history):
        from experiments.final import parts_real as P
        super().__init__(history, P.asks_path(history), FinalReplay(history), preset=",".join(P.VERSIONS))
        self.key, self.title, self.needs = f"parts-real-{history}", f"ICE's parts on {history}, four versions", ()      # the stores were made in December

    def run(self, ctx):
        from experiments.final import parts_real as P
        if not self.asks.exists():
            P.write_asks(self.history)
        return super().run(ctx)

    def missing(self, ctx):
        return []


def parts_real_stages():
    from experiments.final import parts_real as P
    return [PartsRead(h) for h in P.PEOPLE]


class ClassifierTrain(Z.Stage):
    """Retrain the classifier head without the author's test conversations, and on every row (noise); save both and check them against
    the published retraining before any read (classifier_reread.py --train; GPU minutes, 2026-12-20)."""

    def __init__(self):
        super().__init__(key="clf-reread-train", title="classifier heads retrained and checked", unit="checks")

    def total(self, ctx):
        return 1

    def done(self, ctx):
        return int(self.complete(ctx))

    def complete(self, ctx):
        from experiments.final import classifier_reread as C
        check = C.DIR / "train-check.json"
        return check.exists() and json.loads(check.read_text()).get("ok") and all(C.head_path(n).exists() for n in C.HEADS)

    def run(self, ctx):
        log = ctx.dir / f"{self.key}.log"

        def attempt():
            rc = ctx.run_child([sys.executable, "experiments/final/classifier_reread.py", "--train"], log)
            return rc, Z._tail(log)
        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


class ClassifierReread(FinalRead):
    """ICE as tested reads one of the author's histories again with a retrained classifier head (classifier_reread.py; evidence only,
    local GPU, 2026-12-20). Only the reading process sees the head: CLASSIFIER_MODEL_PATH is set for the child and restored after."""

    def __init__(self, history, head):
        from experiments.final import classifier_reread as C
        super().__init__(history, C.asks_of(history), FinalReplay(history), preset="full_default")
        self.head = head
        self.key, self.title, self.needs = f"clf-reread-{head}-{history}", f"{history} read again, head {head}", ("clf-reread-train",)

    def missing(self, ctx):
        return []

    def run(self, ctx):
        from experiments.final import classifier_reread as C
        before = os.environ.get("CLASSIFIER_MODEL_PATH")
        os.environ["CLASSIFIER_MODEL_PATH"] = str(C.head_path(self.head))
        try:
            return super().run(ctx)
        finally:
            if before is None:
                os.environ.pop("CLASSIFIER_MODEL_PATH", None)
            else:
                os.environ["CLASSIFIER_MODEL_PATH"] = before


def vector_rerank_2k_stages():
    """Plain vector search with ICE's reranker at 2K, answered and judged right/wrong (vector_rerank_2k.py; the Qwen set-up, the six
    people's 380 last-point questions; an outside review, 2026-12-20). The prompts are built locally first (no model); then one answer
    and one verdict each, the same reader and judge as the 2K pair it is set beside."""
    from experiments.final import vector_rerank_2k as V
    run, out = ROOT / "logs/final-run-main", []

    def refs(k):
        fp = ROOT / f"logs/final-fourpoint/{k}"
        return dict(questions=["--occurrences", str(Z._rel(fp / "occurrences-union.json"))],
                    ledger=["--ledger", f"logs/final-questions/{k}/ledger.json", "--changes", f"logs/final-questions/{k}/changes.json"])
    for k in REAL:
        units, ans = V.out_dir(k).name, f"dfr-answers-vrr2k-{k}"
        build = Once(f"vrr2k-build-{k}", f"vector + reranker at 2K, prompts built {k} (local, no model)", [V.out_dir(k) / "report.json"],
                     lambda k=k: subprocess.run([sys.executable, "experiments/final/vector_rerank_2k.py", "--history", k], cwd=ROOT, check=True))
        out.append(Group(f"vrr2k-{k}", f"vector + reranker at 2K, answered and graded right/wrong {k}",
                         [build, Z.Answers(k, key=ans, title=f"vector + reranker at 2K answered {k}", units_key=units, needs=(build.key,),
                                           planned=80, answerer=DEFERRED_READER, conditions=(V.COND,)),
                          grade_stage(k, judge=VERDICT_JUDGE, verdicts_only=True, units=units, answers_dir=ans, key=f"vgrade-vrr2k-{k}",
                                      replay=False, needs=(ans,), refs=refs(k))], "calls"))
    return out


def classifier_reread_stages():
    from experiments.final import classifier_reread as C
    return [ClassifierTrain()] + [ClassifierReread(h, head) for head in C.HEADS for h in ("LAP", "SW", "A", "ICE2", "B")]   # quickest first


class PartsLocomoRead(FinalRead):
    """ICE's simpler versions read one LoCoMo conversation again, every question with evidence (parts_locomo.py; evidence only, local GPU, 2026-12-19)."""

    def __init__(self, conv):
        from experiments.final import parts_locomo as P
        super().__init__(P.history(conv), P.asks_path(conv), FinalReplay(P.history(conv)), preset=",".join(P.VERSIONS))
        self.conv = conv
        self.key, self.title, self.needs = f"parts-locomo-{conv}", f"ICE's parts on LoCoMo {conv}, four versions", ()   # the stores were made in December

    def run(self, ctx):
        from experiments.final import parts_locomo as P
        if not self.asks.exists():
            P.write_asks(self.conv)
        return super().run(ctx)

    def missing(self, ctx):
        return []


class PartsFixRead(FinalRead):
    """ICE without its reranker, memory always fetched, read only where ICE without its reranker returned nothing, and on a few others
    (parts_real.py FIX; TRAPS #183, 2026-12-19). The questions are chosen when the stage starts, from the finished parts reads."""

    def __init__(self, key, history, asks, folder, write, needs):
        from experiments.final import parts_real as P
        super().__init__(history, asks, FinalReplay(history), preset=P.FIX)
        self.key, self.title, self.needs = key, f"ICE without its reranker, always fetched, {history}", needs
        self.folder, self.write = folder, write

    def out(self, ctx):
        return self.folder

    def run(self, ctx):
        self.write()
        return super().run(ctx)

    def missing(self, ctx):
        return []


def parts_fix_stages():
    from experiments.final import parts_locomo as L
    from experiments.final import parts_real as P
    six = [PartsFixRead(f"parts-fix-{h}", h, P.fix_path(h), P.out_dir(h),
                        (lambda h=h: P.write_fix_asks(P.fix_path(h), P.questions(h), P.out_dir(h))), ()) for h in P.PEOPLE]
    loco = [PartsFixRead(f"parts-locomo-fix-{c}", L.history(c), L.fix_path(c), L.out_dir(c), (lambda c=c: L.write_fix(c)),
                         (f"parts-locomo-{c}",)) for c in L.CONVERSATIONS]
    return six + loco


class PartsLme(Z.Stage):
    """ICE's simpler versions on FINAL's kept LongMemEval stores, every question with evidence (parts_lme.py; evidence only, local GPU, 2026-12-19)."""

    def __init__(self):
        super().__init__(key="parts-lme", title="ICE's parts on LongMemEval, five versions", unit="contexts", estimate=5.0)

    def _questions(self):
        from experiments.final import parts_lme as P
        if not hasattr(self, "_qs"):
            self._qs = P.questions()
        return self._qs

    def total(self, ctx):
        from experiments.final import parts_lme as P
        return len(self._questions()) * len(P.READ)

    def done(self, ctx):
        from experiments.final import parts_lme as P
        return sum(P.unit(c, q) is not None for q in self._questions() for c in P.READ)

    def complete(self, ctx):
        return self.done(ctx) >= self.total(ctx) > 0

    def missing(self, ctx):
        return []

    def run(self, ctx):
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            return ctx.run_child([sys.executable, "experiments/final/parts_lme.py", "read"], log_path), Z._tail(log_path)

        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


def parts_locomo_stages():
    from experiments.final import parts_locomo as P
    return [PartsLocomoRead(c) for c in P.CONVERSATIONS]


class PartsMoreRead(FinalRead):
    """Versions read after paper 2's first review (2026-12-19), into the first parts reads' folder (parts_real.py MEANING / ADD_ONE,
    parts_locomo.py MORE; experiments/z2/read_passes.py): a meaning search without the reranker, and one part added to the small version."""

    def __init__(self, key, title, history, asks, folder, preset, write=None):
        super().__init__(history, asks, FinalReplay(history), preset=preset)
        self.key, self.title, self.needs, self.folder, self.write = key, title, (), folder, write

    def out(self, ctx):
        return self.folder

    def run(self, ctx):
        if self.write and not self.asks.exists():
            self.write()
        return super().run(ctx)

    def missing(self, ctx):
        return []


class PartsMoreLme(PartsLme):
    """The two meaning versions on LongMemEval (parts_lme.py read --more)."""

    def __init__(self):
        Z.Stage.__init__(self, key="parts-meaning-lme", title="meaning search, reranked or not, always fetched, LongMemEval",
                         unit="contexts", estimate=5.0)

    def total(self, ctx):
        from experiments.final import parts_lme as P
        return len(self._questions()) * len(P.MORE)

    def done(self, ctx):
        from experiments.final import parts_lme as P
        return sum(P.unit(c, q) is not None for q in self._questions() for c in P.MORE)

    def run(self, ctx):
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            return ctx.run_child([sys.executable, "experiments/final/parts_lme.py", "read", "--more"], log_path), Z._tail(log_path)

        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


class MeaningKept(Z.Stage):
    """The audit's quotes credited when a piece given to the answerer entails them (meaning_kept.py; local NLI, GPU, 2026-12-19)."""

    def __init__(self):
        super().__init__(key="meaning-kept", title="words kept, with a paraphrase credited (NLI)", unit="pairs", estimate=0.12)

    def _progress(self):
        from experiments.final import meaning_kept as M
        path = M.DIR / "progress.json"
        return json.loads(path.read_text()) if path.exists() else dict(total=0, done=0)

    def total(self, ctx):
        return self._progress()["total"]

    def done(self, ctx):
        return self._progress()["done"]

    def complete(self, ctx):
        from experiments.final import union as U
        p = self._progress()
        return p["total"] > 0 and p["done"] >= p["total"] and (U.OUT / "MEANING_KEPT.json").exists()

    def run(self, ctx):
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            rc = ctx.run_child([sys.executable, "experiments/final/meaning_kept.py", "score"], log_path)
            if rc == 0:
                rc = ctx.run_child([sys.executable, "experiments/final/meaning_kept.py", "report"], ctx.dir / f"{self.key}-report.log")
            return rc, Z._tail(log_path)

        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


def review1_stages():
    """Paper 2's first review (2026-12-19), in the order to run: the meaning search without the reranker everywhere (run 1), the
    paraphrase check (run 3), then one part added to the small version on the six people (run 2)."""
    from experiments.final import parts_locomo as L
    from experiments.final import parts_real as P
    meaning = [PartsMoreRead(f"parts-meaning-{h}", f"meaning search, not reranked, {h}", h, P.asks_path(h), P.out_dir(h),
                             ",".join(P.MEANING), lambda h=h: P.write_asks(h)) for h in P.PEOPLE]
    meaning += [PartsMoreRead(f"parts-meaning-locomo-{c}", f"meaning search, reranked or not, LoCoMo {c}", L.history(c), L.asks_path(c),
                              L.out_dir(c), ",".join(L.MORE), lambda c=c: L.write_asks(c)) for c in L.CONVERSATIONS]
    addone = [PartsMoreRead(f"parts-addone-{h}", f"one part added to the small version, {h}", h, P.asks_path(h), P.out_dir(h),
                            ",".join(P.ADD_ONE), lambda h=h: P.write_asks(h)) for h in P.PEOPLE]
    return meaning + [PartsMoreLme(), MeaningKept()] + addone


def cheap_test_stages():
    """Which cheap OpenRouter model answers and which judges (maintainer, 2026-12-20; docs/DEFERRED_RUNS.md): 100 of the six people's
    asks with ICE's and vector search's FINAL prompts, answered by each candidate (capped spend, experiments/z2/openrouter_route.py) and
    graded with Muse 1.2's answers by gpt56terra (free); then judge test round 3 on the human verdicts without the author's
    (experiments/final/cheap_test.py, mini_judge.py 3). Run with ICE_OPENAI_PAID_USD=0 and ICE_OPENROUTER_CAP_USD set."""
    from experiments.final import cheap_test as C
    from experiments.final import mini_judge as MJ
    plan = Once("cheap-plan", "cheap test: 100 six-people asks, ICE + vector prompts copied (local)", [C.PLAN],
                lambda: subprocess.run([sys.executable, "experiments/final/cheap_test.py", "plan"], cwd=ROOT, check=True))
    refs = lambda h: dict(questions=["--occurrences", str(Z._rel(ROOT / f"logs/final-fourpoint/{h}/occurrences-union.json"))],
                          ledger=["--ledger", f"logs/final-questions/{h}/ledger.json"])
    share = {h: C.N // len(C.SIX) + (i < C.N % len(C.SIX)) for i, h in enumerate(C.SIX)}
    out = [plan]
    for role in C.ROLES:
        answers = [Z.Answers(h, key=f"cheap-answers-{role}-{h}", title=f"cheap test {role} answers {h}", units_key=f"cheap-units-{h}",
                             needs=("cheap-plan",), planned=2 * share[h], answerer=role, conditions=C.CONDITIONS) for h in C.SIX]
        out.append(Group(f"cheap-answer-{role}", f"cheap test: {role} answers 200 prompts (OpenRouter, capped)", answers, "answers",
                         needs=("cheap-plan",)))
    judge_role = C.judge()                       # ICE_CHEAP_JUDGE: the cheap judge round 3 passes; gpt56terra (free, slow) only as fallback
    for who in ("muse", *C.ROLES):
        grades = [grade_stage(h, judge=judge_role, units=f"cheap-units-{h}",
                              answers_dir=f"cloud-answers-real-{h}" if who == "muse" else f"cheap-answers-{who}-{h}",
                              key=C.grade_key(who, h), verdicts_only=True, replay=False, refs=refs(h),
                              needs=("cheap-plan",) if who == "muse" else (f"cheap-answers-{who}-{h}",)) for h in C.SIX]
        out.append(Group(f"cheap-grade-{who}", f"cheap test: {who}'s answers graded by {judge_role}", grades, "calls",
                         needs=("cheap-plan",) if who == "muse" else (f"cheap-answer-{who}",)))
    judge = Once("cheap-judge", "cheap test: the three as judges on the human verdicts, author's left out (OpenRouter + free)",
                 [MJ.CHEAP_RESULT], lambda: subprocess.run([sys.executable, "experiments/final/mini_judge.py", "3"], cwd=ROOT, check=True))
    glm = Once("glm-judge-test", "GLM judge with low thinking and thinking off, on the human verdicts (OpenRouter)", [MJ.GLM_RESULT],
               lambda: subprocess.run([sys.executable, "experiments/final/mini_judge.py", "4"], cwd=ROOT, check=True))
    report = Once("cheap-report", "cheap test: report (local)", [C.OUT.with_suffix(".md")],
                  lambda: subprocess.run([sys.executable, "experiments/final/cheap_test.py", "report"], cwd=ROOT, check=True))
    report.needs = tuple(f"cheap-grade-{w}" for w in ("muse", *C.ROLES))
    plan20 = Once("cheap20-plan", "thinking-off check: 20 asks, ICE + vector prompts copied (local)", [C.PLAN20],
                  lambda: subprocess.run([sys.executable, "experiments/final/cheap_test.py", "plan20"], cwd=ROOT, check=True))
    plan20.needs = ("cheap-plan",)
    nothink = [Z.Answers(h, key=f"cheap20-answers-{C.NOTHINK}-{h}", title=f"thinking-off check {h}", units_key=f"cheap20-units-{h}",
                         needs=("cheap20-plan",), planned=2 * (4 if h in ("NOVEL", "STORY") else 3), answerer=C.NOTHINK,
                         conditions=C.CONDITIONS) for h in C.SIX]
    low = [Z.Answers(h, key=f"cheap20-answers-{C.LOW}-{h}", title=f"low-thinking check {h}", units_key=f"cheap20-units-{h}",
                     needs=("cheap20-plan",), planned=2 * (4 if h in ("NOVEL", "STORY") else 3), answerer=C.LOW,
                     conditions=C.CONDITIONS) for h in C.SIX]
    return out + [judge, glm, report, plan20,
                  Group("cheap20-answer-nothink", "thinking-off check: Qwen4 35B A3B, thinking off, 40 prompts (OpenRouter, capped)",
                        nothink, "answers", needs=("cheap20-plan",)),
                  Group("cheap20-answer-low", "low-thinking check: Qwen4 35B A3B, reasoning effort low, 40 prompts (OpenRouter, capped)",
                        low, "answers", needs=("cheap20-plan",))]


DEFERRED_READER, DEFERRED_JUDGE = "or-qwen4a3b-low", "or-glm53flash"
MEMORY_SYSTEMS = ("mem0", "amem", "graphiti")


def deferred_stages():
    """The deferred answered runs within the maintainer's budget (2026-12-20; docs/DEFERRED_RUNS.md "PRIORITISED"): one reader, Qwen4 35B
    A3B with low thinking (the cheap test's hand read: as full thinking on 20 asks), one judge, GLM 5.3 Flash (round 3: 94.4% with people,
    level with gpt56terra and Muse 1.3). A new set-up, never mixed with FINAL's Muse tables. In order of importance, each answered then
    graded before the next: (1) the six people: ICE + vector + recent turns re-answered, and Mem0, A-Mem, Graphiti answered for the first
    time; (2) the vector controls; (3) ICE's parts at a real 2K (parts_2k.py); (4) S9's reranker row without the lost rescue (s9_fix.py).
    Grading is VERDICTS ONLY (maintainer 2026-12-20): correct / partial / incorrect, one judge call per answer; no claim checks,
    controls or meaning credit. Run with ICE_OPENROUTER_CAP_USD set: the cap stops every call before the money is spent."""
    from experiments.final import parts_2k as P2
    from experiments.final import s9_fix as S9
    run, out = ROOT / "logs/final-run-main", []
    z4 = os.path.relpath(ROOT / "logs/z4-run-main", run)

    def refs(k):
        fp = ROOT / f"logs/final-fourpoint/{k}"
        return dict(questions=["--occurrences", str(Z._rel(fp / "occurrences-union.json"))],
                    ledger=["--ledger", f"logs/final-questions/{k}/ledger.json", "--changes", f"logs/final-questions/{k}/changes.json"])
    for k in REAL:
        units, ans = f"local-read-real-{k}", f"dfr-answers-real-{k}"
        n = lambda d, cs: sum(len(list((run / d / "units" / c).glob("*.json"))) for c in cs)
        members = [Z.Answers(k, key=ans, title=f"deferred: ICE, vector, recent turns re-answered {k}", units_key=units, needs=(),
                             planned=max(1, n(units, ("full_default", "bare_dated", "recent_only"))), answerer=DEFERRED_READER,
                             conditions=("full_default", "bare_dated", "recent_only"))]
        members += [Z.Answers(k, key=f"dfr-answers-{s}-{k}", title=f"deferred: {s} answered {k}",
                              units_key=f"{z4}/local-z4-wrap-{s}-{k}", needs=(), answerer=DEFERRED_READER, conditions=(s,),
                              planned=max(1, len(list((ROOT / f"logs/z4-run-main/local-z4-wrap-{s}-{k}/units/{s}").glob("*.json")))))
                    for s in MEMORY_SYSTEMS]
        grades = [grade_stage(k, judge=DEFERRED_JUDGE, verdicts_only=True, units=units, answers_dir=ans, key=f"grade-dfr-real-{k}", replay=False, needs=(ans,),
                              refs=refs(k), exclude=("long_dated",))]        # as FINAL's grade-real, without long context
        grades += [grade_stage(k, judge=DEFERRED_JUDGE, verdicts_only=True, units=f"{z4}/local-z4-wrap-{s}-{k}", answers_dir=f"dfr-answers-{s}-{k}",
                               key=f"grade-dfr-{s}-{k}", replay=False, needs=(f"dfr-answers-{s}-{k}",), refs=refs(k)) for s in MEMORY_SYSTEMS]
        out.append(Group(f"dfr-six-{k}", f"deferred 1: six people, ICE + vector + Mem0 + A-Mem + Graphiti answered and graded {k}",
                         members + grades, "calls"))
    for k in REAL:
        units, ans = f"local-read-dated-ctl-{k}", f"dfr-answers-vecctl-{k}"
        out.append(Group(f"dfr-vecctl-{k}", f"deferred 2: vector on the controls + everyday asks, answered and graded {k}",
                         [Z.Answers(k, key=ans, title=f"deferred: vector controls answered {k}", units_key=units, needs=(), planned=80,
                                    answerer=DEFERRED_READER, conditions=("bare_dated", "bare_dated_b2000")),
                          grade_stage(k, judge=DEFERRED_JUDGE, verdicts_only=True, units=units, answers_dir=ans, key=f"grade-dfr-vecctl-{k}", replay=False,
                                      needs=(ans,), refs=refs(k), baseline=(f"local-read-real-{k}", f"dfr-answers-real-{k}"))],
                         "calls", needs=(f"dfr-six-{k}",)))
    for k in REAL:
        units, ans = P2.out_dir(k).name, f"dfr-answers-parts2k-{k}"
        build = Once(f"dfr-parts2k-build-{k}", f"deferred: parts re-packed at a real 2K {k} (local, no model)", [P2.out_dir(k) / "report.json"],
                     lambda k=k: subprocess.run([sys.executable, "experiments/final/parts_2k.py", "--history", k], cwd=ROOT, check=True))
        build.needs = (f"parts-addone-{k}",)
        out.append(Group(f"dfr-parts2k-{k}", f"deferred 3: ICE's parts at a real 2K, answered and graded {k}",
                         [build, Z.Answers(k, key=ans, title=f"deferred: parts at 2K answered {k}", units_key=units, needs=(build.key,),
                                           planned=10 * 70, answerer=DEFERRED_READER, conditions=P2.conditions()),
                          grade_stage(k, judge=DEFERRED_JUDGE, verdicts_only=True, units=units, answers_dir=ans, key=f"grade-dfr-parts2k-{k}", replay=False,
                                      needs=(ans,), refs=refs(k))],
                         "calls", needs=(f"parts-addone-{k}",)))
    asks = Once("dfr-s9fix-asks", "deferred 4: S9's empty reranker-off asks listed (local)", [S9.ASKS],
                lambda: subprocess.run([sys.executable, "experiments/final/s9_fix.py", "asks"], cwd=ROOT, check=True))
    read = PartsMoreRead("dfr-s9fix-read", "deferred 4: S9's 27 empty asks read again, memory always fetched (local GPU)", "S9", S9.ASKS,
                         S9.READ, S9.FIX)
    read.needs = ("dfr-s9fix-asks", "parts-addone-VIDEO")         # after the review run's reads: one GPU reader at a time
    assemble = Once("dfr-s9fix-units", "deferred 4: S9 whole ICE + fixed row assembled (local)", [S9.OUT / "report.json"],
                    lambda: subprocess.run([sys.executable, "experiments/final/s9_fix.py", "assemble"], cwd=ROOT, check=True))
    assemble.needs = ("dfr-s9fix-read",)
    s9ans = Z.Answers("S9", key="dfr-answers-s9fix", title="deferred: S9 whole ICE + fixed row answered", units_key=S9.OUT.name,
                      needs=("dfr-s9fix-units",), planned=542, answerer=DEFERRED_READER, conditions=("full", S9.FIX))
    s9gr = grade_stage("S9", judge=DEFERRED_JUDGE, verdicts_only=True, units=S9.OUT.name, answers_dir=s9ans.key, key="grade-dfr-s9fix", replay=False,
                       needs=(s9ans.key,))
    out += [asks, read, assemble, Group("dfr-s9fix", "deferred 4: S9 whole ICE + reranker-off row without the lost rescue, answered and graded",
                                        [s9ans, s9gr], "calls", needs=("dfr-s9fix-units",))]
    return out


def answers_only_stages():
    """The deferred runs, ANSWERS ONLY (maintainer 2026-12-20, after GLM grading cost ~4x its estimate): the six people's five systems,
    then ICE's parts at a real 2K; the same answer folders as deferred_stages (what is answered is never asked again). No grading."""
    out = []
    for g in deferred_stages():
        if g.key.startswith("dfr-s9fix-"):                        # S9's local steps (list, GPU read, assemble): no model
            out.append(g)
        elif g.key.startswith(("dfr-six-", "dfr-parts2k-", "dfr-vecctl-")) or g.key == "dfr-s9fix":
            members = [m for m in g.members if not isinstance(m, FinalGrade)]
            out.append(Group(g.key.replace("dfr-", "ans-", 1), g.title.replace("answered and graded", "answered only"), members, "calls",
                             needs=tuple(n for n in g.needs if not n.startswith("dfr-six-"))))     # controls need no grading first
    return out


VERDICT_JUDGE = "or-glm53flash-low"


def verdict_stages():
    """Right/wrong grading of every deferred answer by ONE judge, GLM 5.3 Flash with low thinking (maintainer 2026-12-20; round 4 on the
    human verdicts: 92.1% agreement, inside the 5-point bar; $0.00016 a verdict there). Verdicts only: one call per answer, nothing else.
    Own folders (vgrade-...): the night's GLM-default grades of STORY, NOVEL and VIDEO stay where they are, never mixed in."""
    run, out, z4 = ROOT / "logs/final-run-main", [], os.path.relpath(ROOT / "logs/z4-run-main", ROOT / "logs/final-run-main")
    from experiments.final import parts_2k as P2
    from experiments.final import s9_fix as S9

    def refs(k):
        fp = ROOT / f"logs/final-fourpoint/{k}"
        return dict(questions=["--occurrences", str(Z._rel(fp / "occurrences-union.json"))],
                    ledger=["--ledger", f"logs/final-questions/{k}/ledger.json", "--changes", f"logs/final-questions/{k}/changes.json"])
    for k in REAL:
        g = [grade_stage(k, judge=VERDICT_JUDGE, verdicts_only=True, units=f"local-read-real-{k}", answers_dir=f"dfr-answers-real-{k}",
                         key=f"vgrade-real-{k}", replay=False, needs=(f"dfr-answers-real-{k}",), refs=refs(k), exclude=("long_dated",))]
        g += [grade_stage(k, judge=VERDICT_JUDGE, verdicts_only=True, units=f"{z4}/local-z4-wrap-{s}-{k}", answers_dir=f"dfr-answers-{s}-{k}",
                          key=f"vgrade-{s}-{k}", replay=False, needs=(f"dfr-answers-{s}-{k}",), refs=refs(k)) for s in MEMORY_SYSTEMS]
        out.append(Group(f"vgrade-six-{k}", f"right/wrong grades, GLM low: six people, five systems {k}", g, "calls"))
    for k in REAL:
        out.append(Group(f"vgrade-parts2k-{k}", f"right/wrong grades, GLM low: ICE's parts at 2K {k}",
                         [grade_stage(k, judge=VERDICT_JUDGE, verdicts_only=True, units=P2.out_dir(k).name,
                                      answers_dir=f"dfr-answers-parts2k-{k}", key=f"vgrade-parts2k-{k}", replay=False,
                                      needs=(f"dfr-answers-parts2k-{k}",), refs=refs(k))], "calls", needs=(f"ans-parts2k-{k}",)))
    out.append(Group("vgrade-s9fix", "right/wrong grades, GLM low: S9 whole ICE + reranker-off row without the lost rescue",
                     [grade_stage("S9", judge=VERDICT_JUDGE, verdicts_only=True, units=S9.OUT.name, answers_dir="dfr-answers-s9fix",
                                  key="vgrade-s9fix", replay=False, needs=("dfr-answers-s9fix",))], "calls", needs=("ans-s9fix",)))
    return out


def floor_assemble(history):
    """The six people's no-memory floor: the recent turns only, on every question (deferred, maintainer 2026-12-20). The read
    already holds them (local-read-<h>, recent_only on every ask); real_assemble copied only the controls. Copied, never read again."""
    run = ROOT / "logs/final-run-main"
    target, n = run / f"local-read-floor-{history}" / "units" / "recent_only", 0
    target.mkdir(parents=True, exist_ok=True)
    for p in sorted((run / f"local-read-{history}" / "units" / "recent_only").glob("*.json")):
        if json.loads(p.read_text())["ask"].get("kind") == "question":
            (target / p.name).write_text(p.read_text())
            n += 1
    (target.parents[1] / "report.json").write_text(json.dumps(dict(history=history, units=n), indent=1) + "\n")


def last_stages():
    """The last deferred runs on the six people (maintainer 2026-12-20), same reader and judge as verdict_stages, in order of worth:
    ICE at 2K (rebuilt, ice_2k.py) and dated vector at 2K on every ask, the token-fair pair; the no-memory floor (recent turns only);
    then the no-memory controls of every system against the same reader's recent-only replies (`--controls-only`; this judge was
    checked by hand on verdicts, not on this blind comparison)."""
    run, out = ROOT / "logs/final-run-main", []
    z4 = os.path.relpath(ROOT / "logs/z4-run-main", run)

    def refs(k):
        fp = ROOT / f"logs/final-fourpoint/{k}"
        return dict(questions=["--occurrences", str(Z._rel(fp / "occurrences-union.json"))],
                    ledger=["--ledger", f"logs/final-questions/{k}/ledger.json", "--changes", f"logs/final-questions/{k}/changes.json"])
    for k in REAL:
        units, ans = f"local-read-l2k-{k}", f"dfr-answers-l2k-{k}"
        out.append(Group(f"last-2k-{k}", f"last 1: ICE 2K + vector 2K, answered and graded right/wrong {k}",
                         [Once(f"last-units-2k-{k}", f"six people: 2K units assembled {k}", [run / units / "report.json"],
                               lambda k=k: later_assemble(k, real=True)),
                          Z.Answers(k, key=ans, title=f"last: ICE 2K + vector 2K answered {k}", units_key=units, needs=(f"last-units-2k-{k}",),
                                    planned=600, answerer=DEFERRED_READER, conditions=("full_b2000", "bare_dated_b2000")),
                          grade_stage(k, judge=VERDICT_JUDGE, verdicts_only=True, units=units, answers_dir=ans, key=f"vgrade-l2k-{k}",
                                      replay=False, needs=(ans,), refs=refs(k))], "calls"))
    for k in REAL:
        units, ans = f"local-read-floor-{k}", f"dfr-answers-floor-{k}"
        out.append(Group(f"last-floor-{k}", f"last 2: no memory (recent turns only), answered and graded right/wrong {k}",
                         [Once(f"last-units-floor-{k}", f"six people: no-memory units assembled {k}", [run / units / "report.json"],
                               lambda k=k: floor_assemble(k)),
                          Z.Answers(k, key=ans, title=f"last: no memory answered {k}", units_key=units, needs=(f"last-units-floor-{k}",),
                                    planned=300, answerer=DEFERRED_READER, conditions=("recent_only",)),
                          grade_stage(k, judge=VERDICT_JUDGE, verdicts_only=True, units=units, answers_dir=ans, key=f"vgrade-floor-{k}",
                                      replay=False, needs=(ans,), refs=refs(k))], "calls"))
    for k in REAL:
        base = (f"local-read-real-{k}", f"dfr-answers-real-{k}")
        folders = [("real", f"local-read-real-{k}", f"dfr-answers-real-{k}"), ("vecctl", f"local-read-dated-ctl-{k}", f"dfr-answers-vecctl-{k}"),
                   *[(s, f"{z4}/local-z4-wrap-{s}-{k}", f"dfr-answers-{s}-{k}") for s in MEMORY_SYSTEMS],
                   ("l2k", f"local-read-l2k-{k}", f"dfr-answers-l2k-{k}")]
        out.append(Group(f"last-controls-{k}", f"last 3: no-memory controls, every system against recent turns only {k}",
                         [grade_stage(k, judge=VERDICT_JUDGE, controls_only=True, units=u, answers_dir=a, key=f"ctl-{name}-{k}", replay=False,
                                      needs=(a,), refs=refs(k), baseline=base, exclude=("long_dated",)) for name, u, a in folders],
                         "calls", needs=(f"last-2k-{k}",)))
    return out


def second_model_stages():
    """Revisions 41 to 43: ICE and vector search on all 19 LSREP histories, every answer graded right or wrong by the one small OpenAI
    judge the human test chose (MINI_JUDGE.json). Saved answers only: Qwen3.6's first (P20), then Muse 1.2's under the same judge. Run with
    ICE_OPENAI_PAID_USD=0: the free allowance only; at the day's cap the calls wait for 00:00 UTC (logs/run-commands/19-second-model.sh)."""
    judge = (json.loads(MINI_RESULT.read_text()) if MINI_RESULT.exists() else {}).get("chosen")
    if not judge:                                # no candidate passed the human test: nothing may be graded
        return []
    run = ROOT / "logs/final-run-main"

    def part(name, h, units, ans, condition, refs):
        """One system's answers by one model. Every other condition in the folder is left out (S9's holds the whole parts test)."""
        others = tuple(sorted(d.name for d in (run / units / "units").glob("*") if d.name != condition))
        stage = grade_stage(h, judge=judge, units=units, answers_dir=ans, key=f"grade-second-{name}-{h}", verdicts_only=True, replay=False,
                            refs=refs, exclude=others)
        stage.needs = ()                         # answered long ago, by stages a lane no longer lists
        return stage
    out = []
    for model in ("qwen", "muse"):
        for tag, what, hs in SECOND_SUITES:
            grades = []
            for h in hs:
                six = tag == "six"
                refs = dict(questions=["--occurrences", str(Z._rel(ROOT / f"logs/final-fourpoint/{h}/occurrences-union.json"))],
                            ledger=["--ledger", f"logs/final-questions/{h}/ledger.json"]) if six else None
                if model == "qwen":
                    folders, vector = (f"local-read-{h}", f"p20-answers-{h}"), "bare_vector"
                elif six:                        # Muse answered the six with dates only
                    folders, vector = (f"local-read-real-{h}", f"cloud-answers-real-{h}"), "bare_dated"
                else:
                    folders, vector = (f"local-read-{h}", f"cloud-answers-{h}"), "bare_vector"
                grades += [part(f"{model}-ice", h, *folders, "full_default", refs), part(f"{model}-vector", h, *folders, vector, refs)]
            out.append(Group(f"second-{model}-{tag}", f"{dict(qwen='Qwen3.6', muse='Muse 1.2')[model]}'s answers graded by {judge}, {what} (OpenAI, free)",
                             grades, "calls"))
    return out


def local_2k_stages(replays, asks_of):
    """ICE at a 2K memory budget, answered locally (maintainer 2026-12-02; post-FINAL, exploratory; pre-
    registration revision 25; ROADMAP local-2k): every LSREP history read again at `full_b2000` (ICE as it
    runs, memory budget fixed at 2,000 tokens, questions only — the condition LoCoMo's preset already reads)
    from FINAL's kept replay (no replay), into NEW folders local-read-2k-<h>; answered by the local model
    (LOCAL_ANSWERER, thinking off) into local-2k-answers-<h>; graded by the judge of record, verdicts only,
    into grade-local-2k-<h>. Paired later with the full-budget local and cloud answers on the same questions.
    FINAL's local-read-*, cloud-answers-*, grade-* folders are only read."""
    import glob
    reads, answers, grades = [], [], []
    for h in LOCAL_RUN:
        read = FinalRead(h, asks_of[h], replays[h], preset="full_b2000")
        read.key, read.title = f"local-read-2k-{h}", f"read passes {h} at a 2K memory budget"
        reads.append(read)
        planned = len(glob.glob(str(ROOT / f"logs/final-run-main/local-read-{h}/units/full_default/*.json")))
        answers.append(Z.Answers(h, key=f"local-2k-answers-{h}", title=f"ICE at 2K answered locally {h} (Nemotron)",
                                 units_key=f"local-read-2k-{h}", needs=(f"local-read-2k-{h}",), planned=max(1, planned),
                                 answerer=LOCAL_ANSWERER, conditions=("full_b2000",)))
        grades.append(grade_stage(h, judge="muse", units=f"local-read-2k-{h}", answers_dir=f"local-2k-answers-{h}",
                                  key=f"grade-local-2k-{h}", verdicts_only=True, replay=False,
                                  needs=(f"local-2k-answers-{h}",)))
    return [Group("local-read-2k", "ICE at a 2K memory budget: read passes, every LSREP history (GPU)", reads,
                  "contexts"),
            Group("local-2k-answers", "ICE at 2K answered locally — Nemotron 3.5 Lightning (GPU)", answers, "answers",
                  needs=("local-read-2k",)),
            Group("grade-local-2k", "grade ICE-at-2K local answers — Muse 1.3, grades only (cloud)", grades, "calls",
                  needs=("local-2k-answers",))]


def locomo_4omini_dry():
    """Revision 23's third run, its paid dry run first (maintainer 2026-12-02): 10 of conv-26's zep prompts
    (full budget, across LoCoMo's categories) answered by GPT-4o-mini into cloud-answers-LOCOMO-zep4omini-dry,
    to check the answers, the cost and that the model is served before the full run."""
    from experiments.final import locomo_short as LS
    script = "experiments/final/locomo_short.py"
    prep = Once("prep-locomo-4omini-dry", "LoCoMo GPT-4o-mini dry run: 10 zep prompts (local)", [LS.DRY / "build.json"],
                lambda: subprocess.run([sys.executable, script, "build-dry"], cwd=ROOT, check=True),
                inputs=[LS.short_dir("conv-26", "zep") / "build.json"])
    answer = Z.Answers("LOCOMO-4omini-dry", key="cloud-answers-LOCOMO-zep4omini-dry",
                       title="answers LoCoMo GPT-4o-mini dry run", units_key=LS.DRY.name,
                       needs=("prep-locomo-4omini-dry",), planned=10, answerer="gpt4omini")
    return [Group("dry-locomo-4omini", "LoCoMo GPT-4o-mini dry run: 10 answers (cloud, OpenAI key)", [prep, answer],
                  "steps")]


def locomo_short_stages(variant="rag", answerer=None):
    """ICE on LoCoMo with Mem0's short-answer protocol (maintainer 2026-12-02; post-FINAL, ICE only, pre-
    registration revision 23): FINAL's saved ICE retrievals re-answered with a Mem0 answer prompt verbatim
    (experiments/final/locomo_short.py) — variant "rag": its plain-retrieval prompt (first run); "zep": its
    memory-system prompt for one memory block, the one its published Table 1 gave Zep (second run) — F1 /
    BLEU-1 by Mem0's code, no judge. An external reference point beside published LoCoMo numbers, not a
    matched comparison. New folders only (short-read-LOCOMO-*, cloud-answers-LOCOMO-{short,zep}-*,
    short-grade-LOCOMO-*). One key / more workers: ICE_KEY_LINES, ICE_ANSWER_WORKERS on the command."""
    import glob
    from experiments.final import locomo_short as LS
    script = "experiments/final/locomo_short.py"
    run = ROOT / "logs/final-run-main"
    lk = [k for k in LOCOMO]
    sid = lambda k: k.removeprefix("LOCOMO-")
    tag = "short" if variant == "rag" else variant
    n_questions = lambda k: sum(1 for f in glob.glob(str(run / f"local-read-{k}/units/full_default/*.json"))
                                if json.loads(Path(f).read_text())["ask"].get("kind", "question") == "question")
    build = [Once(f"prep-locomo-{tag}-{sid(k)}", f"LoCoMo {tag} prompts {sid(k)}",
                  [LS.short_dir(sid(k), variant) / "build.json"],
                  (lambda s=sid(k): subprocess.run([sys.executable, script, "build", "--sid", s, "--variant",
                                                    "zep" if variant == "zep4omini" else variant], cwd=ROOT, check=True)),
                  inputs=[run / f"local-read-{k}" / "units" / "full_default"]) for k in lk]
    answer = [Z.Answers(f"LOCOMO-{tag}-{sid(k)}", key=LS.answers_dir(sid(k), variant).name,
                        title=f"answers LoCoMo {tag} {sid(k)}", units_key=LS.short_dir(sid(k), variant).name,
                        needs=(f"prep-locomo-{tag}-{sid(k)}",), planned=max(1, 2 * n_questions(k)),
                        conditions=("full_default", "full_b2000"), answerer=answerer) for k in lk]
    score = [Once(f"score-locomo-{tag}-{sid(k)}", f"LoCoMo {tag} F1 / BLEU-1 {sid(k)}",
                  [LS.grade_dir(sid(k), variant) / "report.json"],
                  (lambda s=sid(k): subprocess.run([sys.executable, script, "score", "--sid", s, "--variant", variant],
                                                   cwd=ROOT, check=True)))
             for k in lk]
    what = {"rag": "Mem0's plain-retrieval prompt", "zep": "Mem0's memory-system prompt (Zep's)",
            "zep4omini": "Mem0's memory-system prompt, GPT-4o-mini"}[variant]
    return [Group(f"prep-locomo-{tag}", f"LoCoMo {tag} answers: {what} over ICE's saved retrievals (local)",
                  build, "files"),
            Group(f"cloud-answers-LOCOMO-{tag}", f"LoCoMo {tag} answers: ICE, " + ("GPT-4o-mini" if answerer == "gpt4omini"
                  else "Muse 1.2") + " (cloud)", answer, "answers",
                  needs=(f"prep-locomo-{tag}",)),
            Group(f"score-locomo-{tag}", f"LoCoMo {tag} answers: F1 / BLEU-1, Mem0's code (local, no judge)", score,
                  "files", needs=(f"cloud-answers-LOCOMO-{tag}",))]


def official_stages():
    """Official-protocol checks on public benchmarks (maintainer 2026-12-02; post-FINAL, ICE only; pre-registration
    revision 26; experiments/final/official_judges.py): LongMemEval-S's 100-question slice answered with
    LongMemEval's own reader prompt by GPT-4o-mini and judged by its official GPT-4o judge — FINAL's reads, the
    questions ICE's last check withheld read again from FINAL's kept store with that bar off (and also answered
    as ICE decided), plus a 2K-budget lane; and Mem0's LoCoMo J (GPT-4o-mini) over revision 23's GPT-4o-mini
    answers. The dry group first (3 answers, 3 judgements, 5 J calls). OpenAI calls: the free-allowance guard."""
    script = "experiments/final/official_judges.py"
    run = ROOT / "logs/final-run-main"
    call = lambda *a: (lambda: subprocess.run([sys.executable, script, *a], cwd=ROOT, check=True))
    planned = lambda d, default: (sum(json.loads((d / "build.json").read_text())["units"].values())
                                  if (d / "build.json").exists() else default)
    rescue = Once("lme-reread-rescue", "LongMemEval: ICE's withheld questions read again, bar off (GPU)",
                  [run / "lme-reread" / "report.json"], call("lme-reread", "--mode", "rescue"))
    two = Once("lme-reread-2k", "LongMemEval: every question read again at a 2K memory budget (GPU)",
               [run / "lme-reread-2k" / "report.json"], call("lme-reread", "--mode", "b2000"))
    dry = [Once("prep-lme-official-dry", "LongMemEval official dry run: 3 prompts", [run / "lme-official-dry3" / "build.json"],
                call("lme-build", "--dry", "3"), inputs=[run / "lme-reread" / "report.json"]),
           Z.Answers("lme-official-dry", key="cloud-answers-lme-official-dry3", title="answers LongMemEval official dry run",
                     units_key="lme-official-dry3", needs=("prep-lme-official-dry",), planned=3, answerer="gpt4omini-lme",
                     conditions=("full",)),
           Once("lme-official-judge-dry", "LongMemEval official judge dry run (GPT-4o)",
                [run / "lme-official-judge-dry3" / "report.json"], call("lme-judge", "--dry", "3")),
           Once("locomo-j-dry", "LoCoMo J dry run: 5 calls (GPT-4o-mini)", [run / "locomo-j-official-dry5" / "report.json"],
                call("locomo-j", "--dry", "5"))]
    lme = [Once("prep-lme-official", "LongMemEval official prompts (local)", [run / "lme-official" / "build.json"],
                call("lme-build"), inputs=[run / "lme-reread" / "report.json"]),
           Z.Answers("lme-official", key="cloud-answers-lme-official", title="answers LongMemEval official (GPT-4o-mini)",
                     units_key="lme-official", needs=("prep-lme-official",), planned=planned(run / "lme-official", 216),
                     answerer="gpt4omini-lme",
                     conditions=("full", "full_as_decided", "full_b2000", "full_b2000_as_decided")),
           Once("lme-official-judge", "LongMemEval official judge (GPT-4o)", [run / "lme-official-judge" / "report.json"],
                call("lme-judge"))]
    return [Group("lme-reread", "LongMemEval: withheld questions read again, bar off (GPU)", [rescue], "files"),
            Group("lme-reread-2k", "LongMemEval: every question read again at a 2K budget (GPU)", [two], "files",
                  needs=("lme-reread",)),
            Group("dry-official", "official judges dry run: LongMemEval reader + judge, LoCoMo J (OpenAI)", dry, "steps",
                  needs=("lme-reread",)),
            Group("lme-official", "LongMemEval official: GPT-4o-mini reader, GPT-4o judge (OpenAI)", lme, "steps",
                  needs=("dry-official", "lme-reread-2k")),
            Group("locomo-j", "LoCoMo J, Mem0's judge (GPT-4o-mini) over the GPT-4o-mini answers (OpenAI)",
                  [Once("locomo-j-official", "LoCoMo J (GPT-4o-mini)", [run / "locomo-j-official" / "report.json"],
                        call("locomo-j"))], "files", needs=("dry-official",))]


def locomo_41mini_stages():
    """Pre-registration revision 27 (maintainer 2026-12-02, before any result): ICE's LoCoMo 2K prompts (revision
    23's zep prompts, byte for byte) answered by GPT-4.1-mini and judged by Mem0's J with GPT-4.1-mini — the
    answering model of the 2026 LoCoMo rows above 90. 2K condition only (the full budget is ~24M tokens). Free
    allowance only: the guard pauses at each day's cap, so it spans the reset. Dry group first (5 + 5 calls)."""
    from experiments.final import locomo_short as LS
    from experiments.final import official_judges as OJ
    script = "experiments/final/official_judges.py"
    run = ROOT / "logs/final-run-main"
    call = lambda *a: (lambda: subprocess.run([sys.executable, script, *a], cwd=ROOT, check=True))
    sids = [k.removeprefix("LOCOMO-") for k in LOCOMO]
    dry = [Once("prep-locomo-41mini-dry", "LoCoMo GPT-4.1-mini dry run: 5 2K prompts", [OJ.DRY41 / "build.json"],
                call("locomo41-dry-build")),
           Z.Answers("LOCOMO-41mini-dry", key="cloud-answers-LOCOMO-zep41mini-dry", title="answers LoCoMo GPT-4.1-mini dry",
                     units_key=OJ.DRY41.name, needs=("prep-locomo-41mini-dry",), planned=5, answerer="gpt41mini",
                     conditions=("full_b2000",)),
           Once("locomo-j-41mini-dry", "LoCoMo J GPT-4.1-mini dry run", [run / "locomo-j-zep41mini-gpt41mini-dry5" / "report.json"],
                call("locomo-j", "--setup", "41mini", "--dry", "5"))]
    answers = [Z.Answers(f"LOCOMO-41mini-{s}", key=LS.answers_dir(s, "zep41mini").name,
                         title=f"answers LoCoMo GPT-4.1-mini {s}", units_key=LS.short_dir(s, "zep41mini").name,
                         planned=154, answerer="gpt41mini", conditions=("full_b2000",)) for s in sids]
    judge = Once("locomo-j-41mini", "LoCoMo J, GPT-4.1-mini judge", [run / "locomo-j-zep41mini-gpt41mini" / "report.json"],
                 call("locomo-j", "--setup", "41mini"))
    muse = Once("locomo-j-muse-run", "LoCoMo J (GPT-4o-mini) over Muse 1.2's zep answers",
                [run / "locomo-j-zep-gpt4omini" / "report.json"], call("locomo-j", "--setup", "muse"))
    return [Group("dry-locomo-41mini", "LoCoMo GPT-4.1-mini dry run: 5 answers, 5 J (OpenAI)", dry, "steps"),
            Group("locomo-41mini", "LoCoMo 2K: GPT-4.1-mini answers, then GPT-4.1-mini J (OpenAI)",
                  answers + [judge], "steps", needs=("dry-locomo-41mini",)),
            # revision 28: queued after revision 27 so the two share the free days in order
            Group("locomo-j-muse", "LoCoMo J (GPT-4o-mini) over Muse 1.2's short answers (OpenAI)", [muse], "files",
                  needs=("locomo-41mini",))]


def cloud_2k_stages():
    """ICE and plain vector search at the same 2,000-token memory budget, answered by the model of record
    (maintainer 2026-12-02; post-FINAL, exploratory; pre-registration revision 29). ICE: revision 25's reads
    (local-read-2k-<h>, the same saved prompts the local model answered). Vector: FINAL's own saved ranking cut at
    2,000 tokens (experiments/final/vector_2k.py; local, seconds). Muse 1.2 answers, the judge of record grades
    verdicts only (accuracy; no claim check). New folders only; FINAL's are read."""
    import glob
    script, run = "experiments/final/vector_2k.py", ROOT / "logs/final-run-main"
    n_q = lambda h: max(1, len(glob.glob(str(run / f"local-read-2k-{h}/units/full_b2000/*.json"))))
    reads = [Once(f"local-read-2kvec-{h}", f"vector 2K prompts {h}", [run / f"local-read-2kvec-{h}" / "report.json"],
                  (lambda h=h: subprocess.run([sys.executable, script, "--history", h], cwd=ROOT, check=True)))
             for h in LOCAL_RUN]
    groups = [Group("vec-2k-read", "plain vector at 2K: FINAL's ranking cut at 2,000 tokens (local)", reads, "files")]
    for tag, what, units, cond, needs in (("2k", "ICE at 2K", "local-read-2k", "full_b2000", ()),
                                          ("2kvec", "plain vector at 2K", "local-read-2kvec", "bare_b2000", ("vec-2k-read",))):
        answers = [Z.Answers(h, key=f"cloud-{tag}-answers-{h}", title=f"{what} answered by Muse 1.2 {h}",
                             units_key=f"{units}-{h}", needs=needs, planned=n_q(h), conditions=(cond,)) for h in LOCAL_RUN]
        grades = [grade_stage(h, judge="muse", units=f"{units}-{h}", answers_dir=f"cloud-{tag}-answers-{h}",
                              key=f"grade-cloud-{tag}-{h}", verdicts_only=True, replay=False,
                              needs=(f"cloud-{tag}-answers-{h}",)) for h in LOCAL_RUN]
        groups += [Group(f"cloud-{tag}-answers", f"{what}: answers by Muse 1.2 (cloud, Go)", answers, "answers", needs=needs),
                   Group(f"grade-cloud-{tag}", f"{what}: grades by Muse 1.3, verdicts only (cloud, Go)", grades, "calls",
                         needs=(f"cloud-{tag}-answers",))]
    return groups


def dated_stages():
    """Plain vector search and long context with the dates ICE's pieces carry (maintainer 2026-12-03; post-FINAL,
    exploratory; pre-registration revision 33; experiments/final/dated_baselines.py). Reads are local (no model); Muse
    1.2 answers; Muse 1.3 grades verdicts only, LoCoMo and LongMemEval by their own graders as in FINAL. LSREP first,
    then LongMemEval, then LoCoMo. New folders only. Revision 38: S8 too (its asks join the four-point union beside S1),
    and LSREP's dated answers are graded in full, as every observation of the union is."""
    script, run = "experiments/final/dated_baselines.py", ROOT / "logs/final-run-main"
    lsrep_h = (*LOCAL_RUN, "S8")
    locomo = tuple(f"LOCOMO-{sid}" for sid in ("conv-26", "conv-30", "conv-41", "conv-42", "conv-43", "conv-44", "conv-47",
                                               "conv-48", "conv-49", "conv-50"))
    folder = lambda h: "lme-dated" if h == "LME" else f"local-read-dated-{h}"
    conds = lambda h: {"LME": ("bare_dated", "bare_dated_b2000", "bare_b2000")}.get(
        h, ("bare_dated", "bare_dated_b2000", "bare_b2000", "long_dated") if h.startswith("LOCOMO")
        else ("bare_dated", "bare_dated_b2000", "long_dated"))
    planned = lambda h: max(1, len(list((run / folder(h) / "units").glob("*/*.json"))))
    reads = [Once(f"read-dated-{h}", f"dated prompts {h}", [run / folder(h) / "report.json"],
                  (lambda h=h: subprocess.run([sys.executable, script, "--history", h], cwd=ROOT, check=True)))
             for h in (*lsrep_h, "LME", *locomo)]
    answers = lambda hs: [Z.Answers(h, key=f"cloud-dated-answers-{h}", title=f"dated baselines answered by Muse 1.2 {h}",
                                    units_key=folder(h), needs=("dated-read",), planned=planned(h), conditions=conds(h)) for h in hs]
    lsrep = [grade_stage(h, judge="muse", units=folder(h), answers_dir=f"cloud-dated-answers-{h}", key=f"grade-dated-{h}",
                         replay=False, needs=(f"cloud-dated-answers-{h}",)) for h in lsrep_h]
    lme = [FinalGrade("grade-dated-LME", "grade dated LongMemEval-S (Muse 1.3)",
                      lambda ctx, out: ["experiments/z2/oracle.py", "grade", "--dataset", "s",
                                        "--units", str(Z._rel(ctx.dir / "lme-dated")),
                                        "--answers", str(Z._rel(ctx.dir / "cloud-dated-answers-LME")),
                                        "--out", str(Z._rel(out)), "--upstream-only"], ("cloud-dated-answers-LME",))]
    loc = [locomo_grade(h, units=folder(h), answers_dir=f"cloud-dated-answers-{h}", out_key=f"grade-dated-{h}") for h in locomo]
    for g, h in zip(loc, locomo):
        g.needs = (f"cloud-dated-answers-{h}",)
    out = [Group("dated-read", "dated baselines: FINAL's reads with ICE's stamps (local, no model)", reads, "files")]
    every = (*lsrep_h, "LME", *locomo)
    local = lambda key, what, outputs, flag: [Once(f"{key}-{h}", f"{what} {h}", [outputs(h)], (lambda h=h: subprocess.run(
        [sys.executable, script, "--history", h, flag], cwd=ROOT, check=True))) for h in every]
    # time questions first (maintainer 2026-12-03): vector search only, a few dollars; the full run starts from these answers
    tfolder, tconds = (lambda h: f"local-read-dated-time-{h}"), ("bare_dated", "bare_dated_b2000", "bare_b2000")
    tplan = lambda h: max(1, len(list((run / tfolder(h) / "units").glob("*/*.json"))))
    has = [h for h in every if not (run / tfolder(h) / "report.json").exists()
           or json.loads((run / tfolder(h) / "report.json").read_text())["units"]]          # a history with no time question has nothing
    tneed = lambda h: (f"cloud-dated-time-answers-{h}",)
    tgrades = [grade_stage(h, judge="muse", units=tfolder(h), answers_dir=f"cloud-dated-time-answers-{h}", key=f"grade-dated-time-{h}",
                           verdicts_only=True, replay=False, needs=tneed(h)) for h in has if h in lsrep_h]
    tgrades += [FinalGrade("grade-dated-time-LME", "grade dated LongMemEval-S, time questions (Muse 1.3)",
                           lambda ctx, o: ["experiments/z2/oracle.py", "grade", "--dataset", "s", "--units",
                                           str(Z._rel(ctx.dir / tfolder("LME"))), "--answers",
                                           str(Z._rel(ctx.dir / "cloud-dated-time-answers-LME")), "--out", str(Z._rel(o)), "--upstream-only"],
                           tneed("LME"))]
    for h in locomo:
        g = locomo_grade(h, units=tfolder(h), answers_dir=f"cloud-dated-time-answers-{h}", out_key=f"grade-dated-time-{h}")
        g.needs = tneed(h)
        tgrades.append(g)
    out += [Group("dated-time-read", "dated baselines: the time questions' vector prompts apart (local, no model)",
                  local("read-dated-time", "time questions", lambda h: run / tfolder(h) / "report.json", "--time"), "files", needs=("dated-read",)),
            Group("dated-time-answers", "dated vector search, time questions: answers by Muse 1.2 (cloud, Go)",
                  [Z.Answers(h, key=f"cloud-dated-time-answers-{h}", title=f"dated vector, time questions {h}", units_key=tfolder(h),
                             needs=("dated-time-read",), planned=tplan(h), conditions=tconds) for h in has], "answers", needs=("dated-time-read",)),
            Group("grade-dated-time", "dated vector search, time questions: grades by Muse 1.3 (cloud, Go)", tgrades, "calls",
                  needs=("dated-time-answers",)),
            Group("dated-seed", "dated baselines: the full run starts from the time questions' answers (local)",
                  local("dated-seed", "seed", lambda h: run / f"dated-seed-{h}.json", "--seed"), "files", needs=("dated-read",))]
    for tag, what, hs, grades in (("lsrep", "LSREP", lsrep_h, lsrep), ("lme", "LongMemEval-S", ("LME",), lme),
                                  ("locomo", "LoCoMo", locomo, loc)):
        out += [Group(f"dated-answers-{tag}", f"dated baselines, {what}: answers by Muse 1.2 (cloud, Go)", answers(hs),
                      "answers", needs=("dated-seed",)),
                Group(f"grade-dated-{tag}", f"dated baselines, {what}: grades by Muse 1.3 (cloud, Go)", grades, "calls",
                      needs=(f"dated-answers-{tag}",))]
    public = ("decided 3 Dec: LongMemEval and LoCoMo are dated through their OFFICIAL reader + judge "
              "(GPT-4o-mini; official-dated-* stages, done 8 Dec); a Muse version is only PAPERS_PENDING P21, undecided")
    why = {"dated-answers-lme": public, "grade-dated-lme": public, "dated-answers-locomo": public, "grade-dated-locomo": public,
           # the LSREP time questions are inside the finished dated LSREP run (dated-seed started it from them); what this
           # group has left is LongMemEval's and LoCoMo's time questions, closed with the rest of their Muse dated run
           "dated-time-answers": public + "; the LSREP time questions are inside the finished dated LSREP run",
           "grade-dated-time": public + "; the LSREP time questions are inside the finished dated LSREP run"}
    return [closed(g, why[g.key]) if g.key in why else g for g in out]


def closed(stage, why):
    """A stage the maintainer CLOSED: listed with its reason, never started — it waits on an input that only
    ICE_RUN_WITHDRAWN=1 (on the maintainer's word) supplies, the same guard as revision 37's stages."""
    stage.title = f"CLOSED — {stage.title}"
    inner = stage.missing
    stage.missing = lambda ctx: inner(ctx) + ([] if os.environ.get("ICE_RUN_WITHDRAWN") == "1" else
                                              [f"nothing: CLOSED ({why}); ICE_RUN_WITHDRAWN=1 only on the maintainer's word"])
    return stage


def muse_official_stages():
    """Every Muse 1.2 answer FINAL saved on LongMemEval-S and LoCoMo, baselines and memory systems included, under the official
    (LongMemEval, GPT-4o) and the field's (Mem0's J, GPT-4o-mini) judge (revision 37; OpenAI free allowance).
    WITHDRAWN 2026-12-03 (maintainer, docs/RESULTS_MAP.md "NOT RUN, ON PURPOSE"); run by mistake 2026-12-08 (LongMemEval
    finished, LoCoMo 2,098 of 10,771). Kept on the maintainer's word, not to be continued: a run refuses to start
    unless ICE_RUN_WITHDRAWN=1 is set for it."""
    script, run = "experiments/final/official_judges.py", ROOT / "logs/final-run-main"

    def call(*a):
        def go():
            if os.environ.get("ICE_RUN_WITHDRAWN") != "1":
                raise RuntimeError("revision 37 is WITHDRAWN (docs/RESULTS_MAP.md); set ICE_RUN_WITHDRAWN=1 only on the maintainer's word")
            subprocess.run([sys.executable, script, *a], cwd=ROOT, check=True)
        return go
    return [Group("lme-muse-baselines", "WITHDRAWN rev 37, kept (run by mistake 8 Dec): LongMemEval re-judge of Muse 1.2 baselines, GPT-4o (OpenAI)",
                  [Once("lme-official-judge-muse-baselines", "official judge over Muse's baselines",
                        [run / "lme-official-judge-muse-baselines" / "report.json"], call("lme-muse-baselines"))], "files"),
            Group("locomo-j-final", "WITHDRAWN rev 37, kept, partial (run by mistake 8 Dec): LoCoMo re-judge of Muse 1.2 answers, GPT-4o-mini (OpenAI)",
                  [Once("locomo-j-final-run", "LoCoMo J over FINAL's answers", [run / "locomo-j-final-gpt4omini" / "report.json"],
                        call("locomo-j", "--setup", "final"))], "files")]


FOURPOINT = (*PRIVATE, "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9")
FOURPOINT_CONDITIONS = ("full_default", "bare_dated", "long_dated")
V30K = "bare_dated_b30000"          # vector at 30,000 tokens: its own stages, run LAST (maintainer, 2026-12-06)


class FourPointRead(FinalRead):
    """Revision 38: the four points' asks read from FINAL's own replay checkpoints, under FINAL's main conditions."""

    def __init__(self, history, replay):
        super().__init__(history, ROOT / f"logs/final-fourpoint/{history}/asks.json", replay, preset="final_main")
        self.key, self.title = f"local-read-4p-{history}", f"read passes {history}, four points"
        self.needs = (f"prep-4p-{history}",)


def lsrep4p_assemble(history):
    """One units folder per history for the four points: ICE's own read and the dated vector and long context
    (dated_baselines over the four points' read), as answered and graded. The 30K vector is answered and graded from
    its own folder by v30k_stages, last."""
    run = ROOT / "logs/final-run-main"
    parts = {"full_default": run / f"local-read-4p-{history}", "bare_dated": run / f"local-read-dated-4p-{history}",
             "long_dated": run / f"local-read-dated-4p-{history}"}
    out = run / f"local-read-lsrep4p-{history}"
    n = 0
    for cond, src in parts.items():
        target = out / "units" / cond
        target.mkdir(parents=True, exist_ok=True)
        for p in sorted((src / "units" / cond).glob("*.json")):
            (target / p.name).write_text(p.read_text())
            n += 1
    (out / "report.json").write_text(json.dumps(dict(history=history, units=n), indent=1) + "\n")


def lsrep4p_stages():
    """Revision 38 (maintainer 2026-12-04): every question again at the session end nearest 25/50/75/100% of each old
    history (experiments/final/four_points.py), and plain vector search at a fixed 30,000 tokens, dated
    (experiments/final/vector_fixed.py) — on the four points' asks and on FINAL's own asks. Reads are local (GPU,
    FINAL's replay checkpoints); Muse 1.2 answers, Muse 1.3 grades in full. Private asks are released only after the
    forward walk and the never-said search (`four_points.py check`, cloud)."""
    run = ROOT / "logs/final-run-main"
    py = lambda *a: (lambda: subprocess.run([sys.executable, *a], cwd=ROOT, check=True))
    prep, check, reads, answers_4p, grades = [], [], [], [], []
    for h in FOURPOINT:
        fp = ROOT / f"logs/final-fourpoint/{h}"
        prep.append(Once(f"prep-4p-{h}", f"four points: asks and keys {h}", [fp / "report.json"],
                         py("experiments/final/four_points.py", "--history", h)))
        if h in PRIVATE:
            check.append(Once(f"check-4p-{h}", f"four points: forward walk + never-said search {h} (cloud)",
                              [fp / "walk-audit.json"], py("experiments/final/four_points.py", "check", "--history", h)))
        read = FourPointRead(h, FinalReplay(h))
        # one group per history, so a synthetic history's read never waits on the private keys' cloud checks
        reads.append(Group(f"lsrep4p-read-{h}", f"four points: read, dated vector and long context, units {h} (local, GPU)", [read,
                  Once(f"dated-4p-{h}", f"four points: dated vector and long context {h}",
                       [run / f"local-read-dated-4p-{h}" / "report.json"],
                       py("experiments/final/dated_baselines.py", "--history", h, "--source", f"local-read-4p-{h}")),
                  Once(f"units-4p-{h}", f"four points: units assembled {h}", [run / f"local-read-lsrep4p-{h}" / "report.json"],
                       lambda h=h: lsrep4p_assemble(h))], "files",
            needs=("lsrep4p-prep", "lsrep4p-check") if h in PRIVATE else ("lsrep4p-prep",)))
        answers_4p.append(Z.Answers(h, key=f"cloud-answers-4p-{h}", title=f"four points answered {h}",
                                    units_key=f"local-read-lsrep4p-{h}", needs=(f"units-4p-{h}",), planned=400,
                                    conditions=FOURPOINT_CONDITIONS))
        led = references(h)["ledger"]
        grades += [grade_stage(h, units=f"local-read-lsrep4p-{h}", answers_dir=f"cloud-answers-4p-{h}", key=f"grade-4p-{h}",
                               replay=False, needs=(f"cloud-answers-4p-{h}",),
                               refs=dict(questions=["--occurrences", str(Z._rel(fp / "occurrences.json"))], ledger=led))]
    return [Group("lsrep4p-prep", "four points: asks and keys (local, no model)", prep, "files"),
            Group("lsrep4p-check", "four points: private keys checked (cloud, Go)", check, "files", needs=("lsrep4p-prep",)),
            *reads,
            # one answers group and one grades group per history (maintainer 2026-12-07): a history read is answered
            # and graded in the cloud while the next one reads on the GPU
            *[Group(f"lsrep4p-answers-{h}", f"four points: answers by Muse 1.2, {h} (cloud, Go)", [a], "answers",
                    needs=(f"lsrep4p-read-{h}",)) for h, a in zip(FOURPOINT, answers_4p)],
            *[Group(f"lsrep4p-grade-{h}", f"four points: graded in full by Muse 1.3, {h} (cloud, Go)", [g], "calls",
                    needs=(f"lsrep4p-answers-{h}",)) for h, g in zip(FOURPOINT, grades)]]


def v30k_stages():
    """Plain vector search at a fixed 30,000 tokens, dated (experiments/final/vector_fixed.py, revision 38) — on the
    four points' asks, on FINAL's own asks and on the six people's asks. Moved out of the four-point and six-people
    paths and run LAST of everything (maintainer, 2026-12-06), so no other grade waits on it. Each build reads the
    finished ICE read it extends."""
    run = ROOT / "logs/final-run-main"
    py = lambda *a: (lambda: subprocess.run([sys.executable, *a], cwd=ROOT, check=True))
    local, answers, grades, six = [], [], [], {}
    for h in FOURPOINT:
        fp = ROOT / f"logs/final-fourpoint/{h}"
        local += [Once(f"v30k-4p-{h}", f"four points: vector at 30,000 tokens {h}", [run / f"local-read-v30k-4p-{h}" / "report.json"],
                       py("experiments/final/vector_fixed.py", "--history", h, "--source", f"local-read-4p-{h}")),
                  Once(f"v30k-{h}", f"FINAL's asks: vector at 30,000 tokens {h}", [run / f"local-read-v30k-{h}" / "report.json"],
                       py("experiments/final/vector_fixed.py", "--history", h))]
        answers += [Z.Answers(h, key=f"cloud-answers-v30k-4p-{h}", title=f"four points: vector 30K answered {h}",
                              units_key=f"local-read-v30k-4p-{h}", needs=(f"v30k-4p-{h}",), planned=100, conditions=(V30K,)),
                    Z.Answers(h, key=f"cloud-answers-v30k-{h}", title=f"vector 30K answered {h}",
                              units_key=f"local-read-v30k-{h}", needs=(f"v30k-{h}",), planned=150, conditions=(V30K,))]
        grades += [grade_stage(h, units=f"local-read-v30k-4p-{h}", answers_dir=f"cloud-answers-v30k-4p-{h}",
                               key=f"grade-v30k-4p-{h}", replay=False, needs=(f"cloud-answers-v30k-4p-{h}",),
                               refs=dict(questions=["--occurrences", str(Z._rel(fp / "occurrences.json"))],
                                         ledger=references(h)["ledger"])),
                   grade_stage(h, units=f"local-read-v30k-{h}", answers_dir=f"cloud-answers-v30k-{h}", key=f"grade-v30k-{h}",
                               replay=False, needs=(f"cloud-answers-v30k-{h}",))]
    for k in REAL:
        fp = ROOT / f"logs/final-fourpoint/{k}"
        six[k] = Once(f"v30k-{k}", f"six people: vector at 30,000 tokens {k}", [run / f"local-read-v30k-{k}" / "report.json"],
                      py("experiments/final/vector_fixed.py", "--history", k))
        answers.append(Z.Answers(k, key=f"cloud-answers-v30k-{k}", title=f"six people: vector 30K answered {k}",
                                 units_key=f"local-read-v30k-{k}", needs=(f"v30k-{k}",), planned=900, conditions=(V30K,)))
        grades.append(grade_stage(k, units=f"local-read-v30k-{k}", answers_dir=f"cloud-answers-v30k-{k}", key=f"grade-v30k-{k}",
                                  replay=False, needs=(f"cloud-answers-v30k-{k}",),
                                  refs=dict(questions=["--occurrences", str(Z._rel(fp / "occurrences-union.json"))],
                                            ledger=["--ledger", f"logs/final-questions/{k}/ledger.json",
                                                    "--changes", f"logs/final-questions/{k}/changes.json"])))
    # builds split by what each waits for (maintainer 2026-12-08: the old histories' builds start without waiting for
    # the six's reads); the answers still wait for every build
    builds = [Group("v30k-read", "vector 30K: builds, the 14 histories (local)", local, "files",
                    needs=tuple(f"lsrep4p-read-{h}" for h in FOURPOINT)),
              *[Group(f"v30k-read-{k}", f"vector 30K: build, {k} (local)", [six[k]], "files", needs=(f"real-build-{k}",))
                for k in REAL]]
    return [*builds,
            Group("v30k-answers", "vector 30K: answers by Muse 1.2 (cloud, Go; LAST)", answers, "answers",
                  needs=tuple(g.key for g in builds)),
            Group("v30k-grade", "vector 30K: graded in full by Muse 1.3 (cloud, Go; LAST)", grades, "calls",
                  needs=("v30k-answers",))]


def real_stages(limit=None):
    """Six other real people (pre-registration revision 36): the same replay and reads as FINAL's histories. Replays
    need no question: a checkpoint is a session end. Revision 38: one read over both question sets — the chain's
    reviewed asks (Z2 D4's schedule, controls included) and the four points released after their checks
    (logs/final-fourpoint/<key>/asks-union.json, four_points.py)."""
    out = []
    for k in REAL:
        replay = FinalReplay(k, limit)
        read = FinalRead(k, ROOT / f"logs/final-fourpoint/{k}/asks-union.json", replay, preset="final_main")
        read.needs = (replay.key, f"real-prep-{k}")  # this person's four points made and their keys checked
        out += [replay, read]
    return out


REAL_CONDITIONS = ("full_default", "bare_dated", "long_dated", "recent_only")       # 30K: v30k_stages, last


def ice_2k_stages():
    """ICE at a 2,000-token memory budget for the four points and the six people, rebuilt from their saved full reads
    by ICE's own budget code instead of read again (experiments/final/ice_2k.py; maintainer 2026-12-08; post-FINAL,
    exploratory). First the proof — FINAL's 13 histories rebuilt and compared field by field with FINAL's real 2K
    reads — then the builds, into NEW folders (local-read-2kr-…). Local, no model; reads the stores read-only.
    Answers and grades are cloud work and not built here."""
    run = ROOT / "logs/final-run-main"
    py = lambda *a: (lambda: subprocess.run([sys.executable, *a], cwd=ROOT, check=True))
    proof = [Once(f"ice2k-proof-{h}", f"ICE 2K rebuild checked against FINAL's real 2K reads {h}",
                  [run / "local-read-2kr-proof" / f"{h}.json"], py("experiments/final/ice_2k.py", "--prove", h))
             for h in LOCAL_RUN]
    build = [Once(f"ice2k-4p-{h}", f"four points: ICE at 2K rebuilt {h}", [run / f"local-read-2kr-4p-{h}" / "report.json"],
                  py("experiments/final/ice_2k.py", "--source", f"local-read-4p-{h}", "--history", h)) for h in FOURPOINT]
    build += [Once(f"ice2k-{k}", f"six people: ICE at 2K rebuilt {k}", [run / f"local-read-2kr-{k}" / "report.json"],
                   py("experiments/final/ice_2k.py", "--source", f"local-read-{k}", "--history", k)) for k in REAL]
    return [Group("ice2k-proof", "ICE 2K rebuild: proof against FINAL's real 2K reads (local, no model)", proof, "files"),
            Group("ice2k-build", "ICE 2K rebuilt: four points and six people (local, no model)", build, "files",
                  needs=("ice2k-proof",))]


def vector_control_stages():
    """Plain vector search on the six people's asks that the vector builds left out — the no-memory controls and the
    everyday asks, which ICE was given (maintainer 2026-12-08; post-FINAL, exploratory): dated at ICE's budget and at
    2,000 tokens (dated_baselines.py --controls; no model, minutes) and at 30,000 (vector_fixed.py --controls; the
    embedder needs the GPU to ITSELF, ~23 GB on these histories — run when nothing else holds it). Vector only, NEW
    folders (-ctl-). Answers and grades are cloud work and not built here."""
    run = ROOT / "logs/final-run-main"
    py = lambda *a: (lambda: subprocess.run([sys.executable, *a], cwd=ROOT, check=True))
    dated = [Once(f"vecctl-dated-{k}", f"six people: vector on the controls and everyday asks, dated + 2K {k}",
                  [run / f"local-read-dated-ctl-{k}" / "report.json"],
                  py("experiments/final/dated_baselines.py", "--history", k, "--controls")) for k in REAL]
    v30k = [Once(f"vecctl-v30k-{k}", f"six people: vector on the controls and everyday asks, 30,000 tokens {k}",
                 [run / f"local-read-v30k-ctl-{k}" / "report.json"],
                 py("experiments/final/vector_fixed.py", "--history", k, "--controls")) for k in REAL]
    return [Group("vecctl-dated", "six people: vector on controls + everyday asks, dated and 2K (local, no model)", dated, "files"),
            Group("vecctl-v30k", "six people: vector on controls + everyday asks, 30K (local, GPU ALONE)", v30k, "files")]


def later_assemble(history, real):
    """One units folder per history for the later cloud group (maintainer 2026-12-09/12): ICE at 2K rebuilt
    (`full_b2000`, local-read-2kr-…) and plain vector dated at 2,000 tokens (`bare_dated_b2000`, the dated builds),
    on the four points' asks (*real* False) or the six people's (*real* True). Files copied, never written over."""
    run = ROOT / "logs/final-run-main"
    tag = "" if real else "4p-"
    parts = (("full_b2000", run / f"local-read-2kr-{tag}{history}"), ("bare_dated_b2000", run / f"local-read-dated-{tag}{history}"))
    out, n = run / f"local-read-l2k-{tag}{history}", 0
    for cond, src in parts:
        files = sorted((src / "units" / cond).glob("*.json"))
        if not files:
            raise FileNotFoundError(f"no {cond} units in {src}")
        target = out / "units" / cond
        target.mkdir(parents=True, exist_ok=True)
        for p in files:
            (target / p.name).write_text(p.read_text())
            n += 1
    (out / "report.json").write_text(json.dumps(dict(history=history, units=n), indent=1) + "\n")


def paper1_stages():
    """Paper 1 (ICE v2, the Trust4RSI reviews, 2026-12-12): the revision table — which reference changes replaced a
    fact, and whether each system's first answer after one gave the new or the superseded value — read by paper 1's
    own judge (local gemma-4-12B-AWQ, Docker SGLang) over paper 1's SAVED references and answers; nothing re-run
    (experiments/mature/revision_table.py). Needs the GPU to itself: refused while a Z4 run is alive. Resumes from
    its label cache; planted controls below 0.9 leave it unfinished (revision_table.CONTROLS_FAILED.json)."""
    out = ROOT / "experiments/mature/results/revision_table.json"
    return [JudgeOnce("paper1-revisions", "paper 1: revision table read by paper 1's judge (local GPU, after Graphiti)",
                 [out], lambda: subprocess.run([sys.executable, "experiments/mature/revision_table.py"], cwd=ROOT,
                                               check=True),
                 inputs=[ROOT / "experiments/mature/intermediates/evaluation_raw.json",
                         ROOT / "experiments/mature/intermediates/master_results.json"])]


class JudgeOnce(Once):
    """Once, metered by judge calls: the distinct prompts answered for the current setup (revision_table.calls)
    against revision_table.planned() — pass 1 (424 changes + 6 controls), 20 hand-written pass-2 controls, and per
    replacement four answers + two reference controls (60 judge candidates, or the real changes of the hand check
    in experiments/mature/intermediates/revision_hand_check.json). Empty answers and unfair controls are not asked,
    so the count ends a little under the plan. A run whose planted controls fail (exit 3) says so."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.unit = "calls"

    def _rt(self):
        spec = importlib.util.spec_from_file_location("revision_table", ROOT / "experiments/mature/revision_table.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def done(self, ctx):
        return self._rt().calls()

    def total(self, ctx):
        return max(self._rt().planned(), self.done(ctx))

    def complete(self, ctx):
        return all(o.exists() for o in self.outputs)

    def run(self, ctx):
        try:
            super().run(ctx)
        except subprocess.CalledProcessError as exc:
            if exc.returncode == 3:
                raise RuntimeError("the judge finished, but its planted controls are below 0.9 — not a crash; the "
                                   "report is experiments/mature/results/revision_table.CONTROLS_FAILED.json") from None
            raise


class LocalSpeed(Z.Stage):
    """Timetable 8b(a) / P20: the 20-question local speed test for one backend (experiments/final/local_speed.py),
    metered by the answers it has written. Needs the GPU to itself (refused while a Z4 run is alive)."""

    def __init__(self, backend):
        super().__init__(key=f"local-speed-{backend}", title=f"P20 speed test: {backend} (20 prompts, local GPU)",
                         unit="answers")
        self.backend = backend
        self.path = ROOT / "logs/final-run-main/local-speed" / f"{backend}.jsonl"

    def total(self, ctx):
        return 20

    def done(self, ctx):
        if not self.path.exists():
            return 0
        return len({json.loads(x)["sha"] for x in self.path.read_text().splitlines() if x.strip()})

    def complete(self, ctx):
        return self.done(ctx) >= 20

    def run(self, ctx):
        try:
            subprocess.run([sys.executable, "experiments/final/local_speed.py", "--backend", self.backend],
                           cwd=ROOT, check=True)
        except Exception:
            if ctx.stopping:
                raise Z.Stop() from None
            raise


class ThermalCheck(Z.Stage):
    """The laptop heat check (experiments/final/thermal_check.py; PUBLISHING.md §1 laptop changes log): 15 min of
    P20's real load through Ollama in one laptop setting, sampled every 5 s. Done when its summary exists."""

    def __init__(self, mode):
        super().__init__(key=f"laptop-thermal-{mode}", title=f"laptop heat check: {mode} (15 min, local GPU)",
                         unit="summary")
        self.mode = mode
        self.path = ROOT / "logs/final-run-main/thermal" / f"{mode}.summary.json"

    def total(self, ctx):
        return 1

    def done(self, ctx):
        return int(self.path.exists())

    def complete(self, ctx):
        return self.path.exists()

    def run(self, ctx):
        try:
            subprocess.run([sys.executable, "experiments/final/thermal_check.py", "--mode", self.mode],
                           cwd=ROOT, check=True)
        except Exception:
            if ctx.stopping:
                raise Z.Stop() from None
            raise


def local_speed_stages():
    """Run one at a time (each takes the whole GPU): ollama, sglang, vllm, then ollama-coder (Qwen3-Coder 30B-A3B,
    no thinking mode; maintainer 13 Dec), then ollama-0.40 (qwen3.8 rerun on Ollama 0.40.22 and the new driver) and
    ollama-inkling (inkling-2-mini, thinking on) and ollama-inkling-nothink (thinking off); ollama-0.40-nothink
    (qwen3.8, thinking off); ollama-qwen36 and ollama-qwen36-4lane (Qwen3.6 35B MoE, one question at a time and four
    at once), then both with thinking off, then thinking off two at once. (sglang-mtp does not fit 24 GB: local_speed.py.)"""
    return [LocalSpeed(b) for b in ("ollama", "sglang", "vllm", "ollama-coder", "ollama-0.40", "ollama-inkling",
                                    "ollama-inkling-nothink", "ollama-0.40-nothink", "ollama-qwen36",
                                    "ollama-qwen36-4lane", "ollama-qwen36-nothink", "ollama-qwen36-4lane-nothink",
                                    "ollama-qwen36-2lane-nothink")]


def later_cloud_stages():
    """The LATER cloud group (maintainer 2026-12-09, order 2026-12-12; post-FINAL, exploratory), after the important
    group: first the 2K kinds — ICE at 2K rebuilt (PAPERS_PENDING P29) and plain vector dated at 2K, together, on the
    four points of the 14 old histories and on the six people — then vector on the six's controls and everyday asks
    (P30: dated at ICE's budget and at 2K). Muse 1.2 answers, Muse 1.3 grades in full. The six's controls compare with
    FINAL's own recent-only replies of that person (cloud-answers-real-<k>), so their grades need those answers.
    Everyday asks are answered here and scored by everyday.py with ICE's. Vector 30K: v30k_stages, and the 30K
    controls are not built (decided when the later group reaches them)."""
    run = ROOT / "logs/final-run-main"
    l2k, ctl = [], []
    for h in FOURPOINT:
        fp = ROOT / f"logs/final-fourpoint/{h}"
        unit = Once(f"units-l2k-4p-{h}", f"four points: 2K units assembled {h}", [run / f"local-read-l2k-4p-{h}" / "report.json"],
                    lambda h=h: later_assemble(h, real=False))
        ans = Z.Answers(h, key=f"cloud-answers-l2k-4p-{h}", title=f"four points: ICE 2K rebuilt + vector 2K dated answered {h}",
                        units_key=f"local-read-l2k-4p-{h}", needs=(unit.key,), planned=300,
                        conditions=("full_b2000", "bare_dated_b2000"))
        gr = grade_stage(h, units=f"local-read-l2k-4p-{h}", answers_dir=ans.key, key=f"grade-l2k-4p-{h}", replay=False,
                         needs=(ans.key,), refs=dict(questions=["--occurrences", str(Z._rel(fp / "occurrences.json"))],
                                                    ledger=references(h)["ledger"]))
        l2k.append(Group(f"later-2k-4p-{h}", f"LATER: ICE 2K rebuilt + vector 2K dated, four points {h} (cloud, Go)",
                         [unit, ans, gr], "calls", needs=(f"ice2k-build", f"lsrep4p-read-{h}")))
    for k in REAL:
        fp = ROOT / f"logs/final-fourpoint/{k}"
        refs = dict(questions=["--occurrences", str(Z._rel(fp / "occurrences-union.json"))],
                    ledger=["--ledger", f"logs/final-questions/{k}/ledger.json", "--changes", f"logs/final-questions/{k}/changes.json"])
        base = (f"local-read-real-{k}", f"cloud-answers-real-{k}")
        unit = Once(f"units-l2k-{k}", f"six people: 2K units assembled {k}", [run / f"local-read-l2k-{k}" / "report.json"],
                    lambda k=k: later_assemble(k, real=True))
        ans = Z.Answers(k, key=f"cloud-answers-l2k-{k}", title=f"six people: ICE 2K rebuilt + vector 2K dated answered {k}",
                        units_key=f"local-read-l2k-{k}", needs=(unit.key,), planned=600,
                        conditions=("full_b2000", "bare_dated_b2000"))
        gr = grade_stage(k, units=f"local-read-l2k-{k}", answers_dir=ans.key, key=f"grade-l2k-{k}", replay=False,
                         needs=(ans.key,), refs=refs, baseline=base)
        l2k.append(Group(f"later-2k-{k}", f"LATER: ICE 2K rebuilt + vector 2K dated, six people {k} (cloud, Go)",
                         [unit, ans, gr], "calls", needs=("ice2k-build", f"real-build-{k}", f"real-answers-{k}")))
        cans = Z.Answers(k, key=f"cloud-answers-vecctl-{k}", title=f"six people: vector on controls + everyday answered {k}",
                         units_key=f"local-read-dated-ctl-{k}", needs=(f"vecctl-dated-{k}",), planned=80,
                         conditions=("bare_dated", "bare_dated_b2000"))
        cgr = grade_stage(k, units=f"local-read-dated-ctl-{k}", answers_dir=cans.key, key=f"grade-vecctl-{k}", replay=False,
                          needs=(cans.key,), refs=refs, baseline=base)
        ctl.append(Group(f"later-vecctl-{k}", f"LATER: vector on controls + everyday asks, six people {k} (cloud, Go)",
                         [cans, cgr], "calls", needs=("vecctl-dated", f"real-answers-{k}")))
    return l2k + ctl


def real_assemble(history):
    """The six people's answered units: ICE, dated vector and long context on every question; recent turns only on
    the no-memory controls (MDM and NMH compare against it); ICE on the controls too. 30K: v30k_stages, last."""
    run = ROOT / "logs/final-run-main"
    read, dated = run / f"local-read-{history}", run / f"local-read-dated-{history}"
    out, n = run / f"local-read-real-{history}", 0
    for cond, src, only_controls in (("full_default", read, False), ("recent_only", read, True), ("bare_dated", dated, False),
                                     ("long_dated", dated, False)):
        target = out / "units" / cond
        target.mkdir(parents=True, exist_ok=True)
        for p in sorted((src / "units" / cond).glob("*.json")):
            if only_controls and json.loads(p.read_text())["ask"].get("kind") != "control":
                continue
            (target / p.name).write_text(p.read_text())
            n += 1
    (out / "report.json").write_text(json.dumps(dict(history=history, units=n), indent=1) + "\n")


def real_cloud_stages():
    """The six people after their reads (revision 36 + 38): asks and keys, the checks, dated and 30K builds (local),
    then Muse 1.2 answers and Muse 1.3 grades in full against both question sets' keys. The question chain itself
    (private_chain.sh, the maintainer's review, finalize-final) runs first and by hand: its counts are confirmed
    before the first question is written."""
    run = ROOT / "logs/final-run-main"
    py = lambda *a: (lambda: subprocess.run([sys.executable, *a], cwd=ROOT, check=True))
    prep, local, answers, grades = [], [], [], []
    for k in REAL:
        fp = ROOT / f"logs/final-fourpoint/{k}"
        prep += [Once(f"prep-4p-{k}", f"four points: asks and keys {k}", [fp / "report.json"],
                      py("experiments/final/four_points.py", "--history", k), inputs=[HISTORIES[k].path("asks")]),
                 Once(f"check-4p-{k}", f"four points: forward walk + never-said search {k} (cloud)", [fp / "walk-audit.json"],
                      py("experiments/final/four_points.py", "check", "--history", k), inputs=[HISTORIES[k].path("asks")])]
        local += [Once(f"dated-{k}", f"dated vector and long context {k}", [run / f"local-read-dated-{k}" / "report.json"],
                       py("experiments/final/dated_baselines.py", "--history", k)),
                  Once(f"units-real-{k}", f"units assembled {k}", [run / f"local-read-real-{k}" / "report.json"],
                       lambda k=k: real_assemble(k))]
        answers.append(Z.Answers(k, key=f"cloud-answers-real-{k}", title=f"six people answered {k}",
                                 units_key=f"local-read-real-{k}", needs=(f"units-real-{k}",), planned=900,
                                 conditions=REAL_CONDITIONS))
        grades.append(grade_stage(k, units=f"local-read-real-{k}", answers_dir=f"cloud-answers-real-{k}", key=f"grade-real-{k}",
                                  replay=False, needs=(f"cloud-answers-real-{k}",),
                                  refs=dict(questions=["--occurrences", str(Z._rel(fp / "occurrences-union.json"))],
                                            ledger=["--ledger", f"logs/final-questions/{k}/ledger.json",
                                                    "--changes", f"logs/final-questions/{k}/changes.json"])))
    # one group of each kind per person (maintainer 2026-12-07): a person whose questions are reviewed goes through
    # prep, read, build, answers and grades while the others are still in their question chain
    per = lambda kind, title, stages, unit, needs: [
        Group(f"real-{kind}-{k}", f"{title}, {k}", [s for s in stages if s.key.endswith(f"-{k}")], unit, needs=needs(k))
        for k in REAL]
    return [*per("prep", "six people: four points, asks and keys; checks (cloud)", prep, "files", lambda k: ()),
            *per("build", "six people: dated and units (local)", local, "files", lambda k: (f"local-read-{k}",)),
            *per("answers", "six people: answers by Muse 1.2 (cloud, Go)", answers, "answers", lambda k: (f"real-build-{k}",)),
            *per("grade", "six people: graded in full by Muse 1.3 (cloud, Go)", grades, "calls", lambda k: (f"real-answers-{k}",))]


class EverydayGrade(ClaimRecheck):
    """The everyday questions' replies scored (experiments/final/everyday.py) — waits for the maintainer's locked key."""

    def missing(self, ctx):
        key = ROOT / "logs/final-run-main/everyday/key.json"
        return [] if key.exists() else [f"{Z._rel(key)} (the maintainer's key: everyday.py lock FILE)"]


def everyday_stages():
    """The 47 advice questions scored as everyday questions on FINAL's saved replies (revision 34; maintainer 2026-12-03)."""
    d = ROOT / "logs/final-run-main/everyday"
    return [Group("everyday-grade", "everyday questions: saved replies scored by Muse 1.3 (cloud, Go)",
                  [EverydayGrade("everyday-grade-calls", "everyday questions: 423 saved replies", ["experiments/final/everyday.py", "grade"],
                                 d / "verdicts.json", [d / "raw.jsonl"], lambda: 423)], "calls")]


def official_dated_stages():
    """The vector baselines on LongMemEval-S and LoCoMo under the official readers and judges, with and without dates (revision 35,
    maintainer 2026-12-03; experiments/final/official_dated.py). OpenAI free allowance: run with ICE_OPENAI_PAID_USD=0 and
    ICE_OPENAI_STOP_AT_CAP=1. Order: LongMemEval, LoCoMo at 2K with dates, LoCoMo at 2K without."""
    script, run = "experiments/final/official_dated.py", ROOT / "logs/final-run-main"
    call = lambda *a: (lambda: subprocess.run([sys.executable, script, *a], cwd=ROOT, check=True))
    sids = [k.removeprefix("LOCOMO-") for k in LOCOMO]
    lme_conds = ("bare_dated", "bare_dated_b2000", "bare_vector", "bare_b2000")
    groups = [Group("official-dated-read", "official dated baselines: prompts (local)",
                    [Once("prep-official-dated", "official dated prompts", [run / "official-dated-lme/build.json"], call("build"))], "files"),
              Group("official-dated-lme", "LongMemEval: vector baselines, GPT-4o-mini reading, official GPT-4o judge (OpenAI)",
                    [Z.Answers("official-dated-lme", key="cloud-official-dated-lme", title="answers LongMemEval vector baselines",
                               units_key="official-dated-lme", needs=("prep-official-dated",), planned=400, answerer="gpt4omini-lme",
                               conditions=lme_conds),
                     Once("judge-official-dated-lme", "official judge, vector baselines", [run / "official-dated-judge-lme/report.json"],
                          call("judge-lme"))], "steps", needs=("official-dated-read",))]
    for cond, what in (("bare_dated_b2000", "with dates"), ("bare_b2000", "without dates")):
        tag = "dated" if "dated" in cond else "undated"
        groups.append(Group(f"official-{tag}-locomo", f"LoCoMo 2K vector {what}: GPT-4o-mini answers and J (OpenAI)",
                            [Z.Answers(f"official-{tag}-{s}", key=f"cloud-official-dated-LOCOMO-{cond}-{s}", title=f"answers LoCoMo vector {what} {s}",
                                       units_key=f"official-dated-LOCOMO-{s}", needs=("prep-official-dated",), planned=154, answerer="gpt4omini",
                                       conditions=(cond,)) for s in sids]
                            + [Once(f"judge-official-{tag}-locomo", f"LoCoMo J, vector {what}",
                                    [run / f"official-dated-judge-locomo-{cond}/report.json"], call("judge-locomo", cond))],
                            "steps", needs=("official-dated-lme",) if tag == "dated" else ("official-dated-locomo",)))
    return groups


def lme_muse_stages():
    """LongMemEval-S with Muse 1.2 (revision 30, maintainer 2026-12-02): the 8 questions ICE's last check withheld in
    FINAL answered again in FINAL's own prompt with that memory shown, judged by Muse 1.3 as FINAL's were; then
    FINAL's 100 ICE answers and those 8 judged by LongMemEval's official judge (gpt-4o-2024-08-06; OpenAI free
    allowance). An unofficial reader (ICE's prompt) under the official judge."""
    script, run = "experiments/final/official_judges.py", ROOT / "logs/final-run-main"
    call = lambda *a: (lambda: subprocess.run([sys.executable, script, *a], cwd=ROOT, check=True))
    units, ans = "lme-muse-forced", "cloud-answers-lme-muse-forced"
    members = [Once("prep-lme-muse-forced", "the 8 withheld questions, memory shown", [run / units / "build.json"],
                    call("lme-muse-build"), inputs=[run / "lme-reread" / "report.json"]),
               Z.Answers("lme-muse-forced", key=ans, title="answers by Muse 1.2", units_key=units,
                         needs=("prep-lme-muse-forced",), planned=8, conditions=("full_forced",)),
               FinalGrade("grade-lme-muse-forced", "grade the 8 re-answers (Muse 1.3)",
                          lambda ctx, out: ["experiments/z2/oracle.py", "grade", "--dataset", "s",
                                            "--units", str(Z._rel(ctx.dir / units)), "--answers", str(Z._rel(ctx.dir / ans)),
                                            "--out", str(Z._rel(out)), "--upstream-only"], (ans,))]
    return [Group("lme-muse-forced", "LongMemEval: the 8 withheld questions by Muse 1.2, judged by Muse 1.3 (cloud, Go)",
                  members, "steps"),
            Group("lme-muse-official", "LongMemEval: Muse 1.2's answers under the official GPT-4o judge (OpenAI)",
                  [Once("lme-official-judge-muse", "official judge over Muse's answers",
                        [run / "lme-official-judge-muse" / "report.json"], call("lme-muse-judge"))], "files",
                  needs=("lme-muse-forced",))]


def recheck_stages():
    """`recheck-claims-sample` (the human sample, then its validation), then `recheck-claims` — every
    LSREP grade folder of FINAL and Z4, one member each, gated on the validation."""
    from experiments.final import claim_recheck as R
    script = "experiments/final/claim_recheck.py"

    def planned(d, keys=None):
        cache = {}

        def count():
            if "n" not in cache:
                cache["n"] = len(R.calls_of(R.flagged(json.loads((d / "grades.json").read_text())["graded"], keys)))
            return cache["n"]
        return count

    sample = R.sample_keys() if (R.HUMAN / "key.json").exists() else {}
    sample_counts = [planned(R.FINAL / f"grade-{h}", keys) for h, keys in sample.items()]
    validate = Once("recheck-claims-validate", "claim re-check: validate on the human labels (local)",
                    [ClaimRecheck.VALIDATION],
                    # no `inputs`: the sample member just before it writes claims-recheck.json, and a Group
                    # reports its members' missing inputs before any member runs (2026-12-01: it did, and the
                    # stage never started)
                    lambda: subprocess.run([sys.executable, script, "validate"], cwd=ROOT, check=False))
    out = [Group("recheck-claims-sample", "claim re-check: the human sample (cloud), then its validation",
                 [ClaimRecheck("recheck-claims-sample-calls", "claim re-check: human sample answers",
                               [script, "sample"], R.HUMAN / "claims-recheck.json",
                               [R.FINAL / f"grade-{h}" / "claims-recheck-raw.jsonl" for h in sample],
                               lambda: sum(c() for c in sample_counts), gated=False), validate], "calls")]
    dirs = R.grade_dirs()
    counts = [planned(d) for _, d in dirs]
    whole = ClaimRecheck("recheck-claims", f"claim re-check: all {len(dirs)} LSREP grade folders, FINAL + Z4 (cloud, one pool)",
                         [script, "all"], None, [d / "claims-recheck-raw.jsonl" for _, d in dirs],
                         lambda: sum(c() for c in counts))
    whole.outputs = [d / "claims-recheck.json" for _, d in dirs]
    whole.needs = ("recheck-claims-sample",)
    out.append(closed(whole, "1 Dec: the validation failed, 18 of 94 stated flags cleared; SCA is reported as a band instead"))
    return out


class RelevanceUnits(Z.Stage):
    """LongMemEval-S's `full` prompts with the memory-use sentence appended (oracle.relevance_units):
    CPU only, seconds — no read, no GPU."""
    KEY = "explore-lmes-instr-units"

    def __init__(self):
        super().__init__(key=self.KEY, title="LongMemEval-S + memory-use sentence: prompts (exploratory)",
                         needs=("local-lmes",), unit="questions")

    def _count(self, ctx, condition, folder):
        return len(list((ctx.dir / folder / "units" / condition).glob("*.json")))

    def total(self, ctx):
        return self._count(ctx, "full", "local-lmes") or 100

    def done(self, ctx):
        return self._count(ctx, "instr_relevance", self.KEY)

    def complete(self, ctx):
        return self._count(ctx, "full", "local-lmes") > 0 and self.done(ctx) == self.total(ctx)

    def run(self, ctx):
        from experiments.z2 import oracle
        oracle.relevance_units(ctx.dir / "local-lmes", ctx.dir / self.KEY)
        return "done" if self.complete(ctx) else "stuck"


class ControlCalls(Z.Stage):
    """No-memory controls written by a child process (experiments/final/no_memory_controls.py), metered
    by its cloud calls — one write and one check per control — so the meter moves while it works
    (FINAL revision 5)."""

    def __init__(self, key, title, cmd, outputs, calls_glob, planned, *, inputs=(), needs=()):
        super().__init__(key=key, title=title, unit="calls", estimate=3.0, needs=tuple(needs))
        self.cmd, self.outputs, self.calls_glob, self.planned = cmd, [Path(o) for o in outputs], calls_glob, planned
        self.inputs = [Path(i) for i in inputs]

    def _rows(self):
        rows = []
        for path in ROOT.glob(self.calls_glob):
            rows += [line for line in path.read_text().splitlines() if line.strip()]
        return rows

    def total(self, ctx):
        return self.planned

    def done(self, ctx):
        made = len(self._rows())
        return max(made, self.planned) if self.complete(ctx) else made   # past the plan counts on

    def rate(self, ctx):
        secs = [json.loads(r).get("seconds") for r in self._rows()[-30:]]
        secs = sorted(s for s in secs if s)
        return secs[len(secs) // 2] if len(secs) >= 5 else None

    def complete(self, ctx):
        return all(o.exists() for o in self.outputs)

    def missing(self, ctx):
        return [str(Z._rel(i)) for i in self.inputs if not i.exists()]

    def run(self, ctx):
        log = ctx.dir / f"{self.key}.log"
        attempt = lambda: (ctx.run_child([sys.executable, *self.cmd], log), Z._tail(log))
        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


def locomo_controls_stage():
    from experiments.final.no_memory_controls import PER
    outputs = [HISTORIES[k].path("asks").with_name("controls.json") for k in LOCOMO]
    return ControlCalls("prep-locomo-controls", f"LoCoMo no-memory controls ({PER} per conversation; cloud)",
                        ["experiments/final/no_memory_controls.py", "locomo"], outputs,
                        "logs/final-locomo/*/controls/*/questions-raw.jsonl", len(LOCOMO) * PER * 2,
                        inputs=[HISTORIES[k].path("asks") for k in LOCOMO])


def synth_controls_stage(sid):
    from experiments.synth.keys import checkpoints
    from experiments.synth.plans import PLANS
    points = len(checkpoints(json.loads((PLANS / f"{sid}.json").read_text())))
    h = HISTORIES[sid]
    return ControlCalls(f"prep-controls-{sid}", f"no-memory controls {sid} (one per checkpoint; cloud)",
                        ["experiments/final/no_memory_controls.py", "synth", "--id", sid],
                        [h.path("asks").with_name("controls.json")],
                        f"logs/final-synth/{sid}/controls/*/questions-raw.jsonl", points * 2,
                        inputs=[h.path("originals")], needs=(f"prep-generate-{sid}",))


class WaitFor(Z.Stage):
    """Inputs produced outside this runner (the private question chain + maintainer review)."""

    def __init__(self, key, title, path):
        super().__init__(key=key, title=title, unit="files")
        self.path = Path(path)

    def total(self, ctx):
        return 1

    def done(self, ctx):
        return int(self.path.exists())

    def complete(self, ctx):
        return self.path.exists()

    def missing(self, ctx):
        return [] if self.path.exists() else [str(Z._rel(self.path))]

    def run(self, ctx):
        return "done" if self.path.exists() else "stuck"


class SynthGenerate(Z.Stage):
    """Turn-by-turn generation of one synthetic conversation (experiments/synth/generate.py; cloud)."""

    def __init__(self, sid):
        h = HISTORIES[sid]
        super().__init__(key=f"prep-generate-{sid}", title=f"generate {sid}", unit="turns", estimate=20.0,
                         needs=("prep-synth-derive",))
        self.sid, self.turns, self.out = sid, h.turns, ROOT / f"logs/final-synth/{sid}"

    def total(self, ctx):
        return self.turns

    def done(self, ctx):
        path = self.out / "turns.jsonl"
        return sum(1 for line in path.read_text().splitlines() if line.strip()) if path.exists() else 0

    def complete(self, ctx):
        status = self.out / "status.json"
        return status.exists() and json.loads(status.read_text()).get("finished") is True

    def run(self, ctx):
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            cmd = [sys.executable, "experiments/synth/generate.py", "--plan", self.sid, "--out", str(Z._rel(self.out))]
            return ctx.run_child(cmd, log_path), Z._tail(log_path)

        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


class LongMemEvalS(Z.Oracle):
    """The pinned 100-instance LongMemEval-S slice (experiments/z2/oracle.py --dataset s)."""

    SLICE = ROOT / "experiments/lme/final_slice.json"
    WORKERS = int(os.environ.get("Z2_S12_WORKERS", "2"))

    def __init__(self):
        super().__init__()
        # metered in TURNS (2026-11-13): a question is ~250 turns and ~2.5 h, so a question meter
        # sat at 0/100 for hours; the title carries the question count. Estimate: the first two
        # questions took 33-38 s a turn per worker, two workers side by side.
        self.key, self.unit, self.estimate = "local-lmes", "turns", 17.0
        self._questions = None

    @property
    def title(self):
        q = self._questions
        return f"LongMemEval-S, {q[0]}/{q[1]} questions" if q else "LongMemEval-S slice (replay + reads)"

    @title.setter
    def title(self, value):
        pass                                         # the dataclass sets one; this one is computed

    def database(self, ctx):
        return f"ice_final_{safe(ctx.name)}_lmes"

    def _progress(self, ctx):
        from experiments.z2 import oracle
        p = oracle.turn_progress(self.out(ctx))
        size = json.loads(self.SLICE.read_text())["size"]
        self._questions = (p["questions"], p["total_questions"] or size)
        return p

    def total(self, ctx):
        return self._progress(ctx)["total_turns"] or 25_000   # until a run writes turn_plan.json

    def done(self, ctx):
        return self._progress(ctx)["turns"]

    def rate(self, ctx):
        pace = self._progress(ctx)["seconds_per_turn"]
        return pace / self.WORKERS if pace else None

    def complete(self, ctx):
        p = self._progress(ctx)
        return p["questions"] >= (p["total_questions"] or json.loads(self.SLICE.read_text())["size"])

    def run(self, ctx):
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            cmd = [sys.executable, "experiments/z2/oracle.py", "run", "--dataset", "s", "--slice",
                   str(Z._rel(self.SLICE)), "--database", self.database(ctx), "--out", str(self.out(ctx).relative_to(ROOT)),
                   # questions side by side, as Z2's S12 (this stage built its own command and ran one
                   # at a time: ~3,500 s a question, the heaviest single local stage)
                   "--workers", os.environ.get("Z2_S12_WORKERS", "2")]
            return ctx.run_child(cmd, log_path), Z._tail(log_path)

        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


class FinalGrade(Z.Stage):
    """Cloud judging of one history's answers (experiments/z2/grade.py, or a dataset's own grader)."""

    def __init__(self, key, title, cmd_args, needs, judge="muse", waits=None, out_key=None):
        super().__init__(key=key, title=title, needs=tuple(needs), unit="calls", estimate=3.0)
        self.cmd_args, self.judge, self.waits, self.out_key = cmd_args, judge, waits, out_key

    def missing(self, ctx):
        return self.waits() if self.waits else []

    def out(self, ctx):
        return ctx.dir / (self.out_key or self.key)

    def mark(self, ctx):
        """This stage's own finished mark (revision 15: a later pass grades into the same folder)."""
        return self.out(ctx) / f"status-{self.key}.json"

    # the grader's own count of its work (meter.json: grade.py's judge calls per phase, or the
    # BEAM / LoCoMo graders' answers); done is what its durable results file holds
    PHASES = ("grade", "claims", "rank", "controls", "semantic", "answers")
    RESULTS = ("grade-raw.jsonl", "beam-grades.jsonl", "locomo-grades.jsonl")

    RAW = ("grade-raw.jsonl", "beam-grade-raw.jsonl", "locomo-raw.jsonl")
    WORKERS = judge_workers()                    # every grader's calls side by side (its rate divides by it)

    def planned(self, ctx):
        """This stage's own plan (`--plan-only`), kept apart from the grader's live meter.json:
        a later pass (revision 15) grades into the same folder, so meter.json is the first pass's."""
        return self.out(ctx) / f"meter-plan-{self.key}.json"

    def started(self, ctx):
        return (self.out(ctx) / f"started-{self.key}").exists()

    def total(self, ctx):
        live, plan = self.out(ctx) / "meter.json", self.planned(ctx)
        later = bool(self.out_key) and self.out_key != self.key
        if self.started(ctx) or (not later and live.exists()):
            path = live
        else:
            if not plan.exists():
                self.plan(ctx)
            path = plan
        calls = self._calls(path)
        if calls is None:                        # not planned yet (inputs missing) or mid-write
            return 1
        if path == plan and later:               # its own share: the first pass's calls are in its plan too
            first = self._first_pass(live, plan)
            calls -= first if first is not None else (self._calls(self.out(ctx) / f"meter-plan-{self.out_key}.json") or 0)
        return max(1, calls)

    def _phases(self, path):
        try:
            return json.loads(path.read_text())
        except (OSError, ValueError):
            return None

    def _calls(self, path):
        m = self._phases(path)
        return None if m is None else sum(m.get(k, 0) for k in self.PHASES)

    def _first_pass(self, live, plan):
        """The first pass's calls on the plan's own terms. Its meter holds the REAL claim count once
        grading is done, while the plan's claims are an estimate (graded x a share); subtracting the
        real count from the estimate went below zero and showed every later pass as 0/1 (2026-11-17:
        S4 2,109 planned - 2,527 done). So its claims are re-estimated at the plan's own share."""
        first, whole = self._phases(live), self._phases(plan)
        if first is None:
            return None
        share = whole.get("claims", 0) / whole["grade"] if whole and whole.get("grade") else None
        if share is not None and not first.get("claims_estimated", True):
            first = dict(first, claims=round(first.get("grade", 0) * share))
        return sum(first.get(k, 0) for k in self.PHASES)

    def plan(self, ctx):
        """The grader's own call count before the stage starts (`--plan-only FILE`, no judge call),
        once per process — a stage not started used to show 0/1 and left ~0 (2026-11-15)."""
        tried = ctx.__dict__.setdefault("_planned", set())
        needs = self.needs or getattr(self, "group_needs", ())
        inputs = [n for n in needs if not n.startswith(("grade-", "audit-"))]   # those only order the run
        if self.key in tried or self.missing(ctx) or any(ctx.need_status(n) != "done" for n in inputs):
            return                               # its answers are not all in: the count would be short
        tried.add(self.key)
        self.out(ctx).mkdir(parents=True, exist_ok=True)
        cmd = [sys.executable, *self.cmd_args(ctx, self.out(ctx)), "--judge", self.judge,
               "--plan-only", str(self.planned(ctx))]
        try:
            subprocess.run(cmd, cwd=ROOT, capture_output=True, timeout=600, check=False)
        except subprocess.TimeoutExpired:
            pass

    def rate(self, ctx):
        """Measured seconds per judge call: the median of the last calls' own durations over the
        graders' 4 side by side (none until 8 calls are saved)."""
        for name in self.RAW:
            path = self.out(ctx) / name
            if not path.exists():
                continue
            with path.open("rb") as handle:
                handle.seek(max(0, path.stat().st_size - 400_000))
                lines = handle.read().decode("utf-8", "replace").splitlines()[1:]
            secs = []
            for line in lines[-64:]:
                try:
                    secs.append(float(json.loads(line)["seconds"]))
                except (ValueError, KeyError, TypeError):
                    continue
            if len(secs) >= 8:
                return sorted(secs)[len(secs) // 2] / self.WORKERS
        return None

    def done(self, ctx):
        if self.complete(ctx):
            return self.total(ctx)
        if self.out_key and self.out_key != self.key and not self.started(ctx):
            return 0                             # a later pass not begun: what is there is the first pass's
        for name in self.RESULTS:
            path = self.out(ctx) / name
            if path.exists():
                return sum(1 for line in path.open() if line.strip())   # past the plan counts on
        return 0

    def complete(self, ctx):
        mark = self.mark(ctx)
        if mark.exists():
            return json.loads(mark.read_text()).get("finished") is True
        if self.out_key and self.out_key != self.key:
            return False                             # a later pass: only its own mark counts
        status = self.out(ctx) / "status.json"       # a stage finished before revision 15
        return status.exists() and json.loads(status.read_text()).get("finished") is True

    def run(self, ctx):
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            status = self.out(ctx) / "status.json"
            status.unlink(missing_ok=True)
            self.out(ctx).mkdir(parents=True, exist_ok=True)
            (self.out(ctx) / f"started-{self.key}").touch()   # from here the grader's live meter.json counts
            cmd = [sys.executable, *self.cmd_args(ctx, self.out(ctx)), "--judge", self.judge]
            rc = ctx.run_child(cmd, log_path)
            if rc == 0 and not status.exists():
                status.write_text(json.dumps(dict(finished=True)) + "\n")
            if rc == 0 and json.loads(status.read_text()).get("finished") is True:
                self.mark(ctx).write_text(status.read_text())
            return rc, Z._tail(log_path)

        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


class SubsetStage(FinalGrade):
    """The cloud-answerer subset (experiments/final/cloud_subset.py): the subset answerer's answers,
    then Muse's grades, for S9, B and S5, on one meter — answers saved plus judge calls saved. As a
    plain FinalGrade it read only its own empty folder and showed 0/1 throughout, so every grader retry
    (exit 3, a call pending) counted as a failure without progress and the stage went stuck after
    three (2026-11-30)."""

    CONTEXTS = 25 * 3          # cloud_subset's default: 25 asks x full ICE, plain vector, long context
    CALLS_PER_ANSWER = 2.3     # Muse's judge calls per answer before grading starts (measured on S9)

    def __init__(self, key, title, cmd_args, needs):
        super().__init__(key, title, cmd_args, needs)
        self.unit = "answers+calls"

    @staticmethod
    def _lines(path):
        return sum(1 for line in path.open() if line.strip()) if path.exists() else 0

    def _part(self, ctx, h):
        """(planned, done) for one history: distinct prompts + judge calls, and what is saved of each."""
        answers, grades = ctx.dir / f"subset-answers-{h}", ctx.dir / f"subset-grade-{h}"
        try:
            prompts = len(set(json.loads((answers / "index.json").read_text())["index"].values()))
        except (OSError, ValueError, KeyError):
            prompts = self.CONTEXTS
        graded = self._lines(grades / "grade-raw.jsonl")
        calls = self._calls(grades / "meter.json")      # grade.py's own count once it has started
        calls = round(prompts * self.CALLS_PER_ANSWER) if calls is None else calls
        return prompts + max(calls, graded), min(self._lines(answers / "answers.jsonl"), prompts) + graded

    def total(self, ctx):
        return sum(self._part(ctx, h)[0] for h in SUBSET)

    def done(self, ctx):
        return self.total(ctx) if self.complete(ctx) else sum(self._part(ctx, h)[1] for h in SUBSET)

    def rate(self, ctx):
        for h in reversed(SUBSET):                     # the history graded most recently first
            r = grade_stage(h, units=f"subset-read-{h}", answers_dir=f"subset-answers-{h}",
                            key=f"subset-grade-{h}").rate(ctx)
            if r:
                return r
        return None


def grade_stage(history, repeat="", judge="muse", *, units=None, answers_dir=None, key=None, verdicts_only=False,
                needs=None, replay=True, waits=None, exclude=(), out_key=None, refs=None, baseline=None, controls_only=False):
    """grade.py with the references and ledger each kind of history uses; the scoring report
    gets the replay's timings and, for B and S9, the background audit (fidelity)."""
    rel = lambda path: str(Z._rel(path))
    read, ans = units or f"local-read-{history}{repeat}", answers_dir or f"cloud-answers-{history}{repeat}"
    refs = refs or references(history)
    audited = history in AUDITED and not repeat and not verdicts_only and not controls_only

    def args(ctx, out):
        extra = (["--replay", rel(ctx.dir / f"local-replay-{history}{repeat}" / "progress.jsonl")] if replay else []) \
            + ["--no-ranking"]
        if audited:
            extra += ["--audit", rel(ctx.dir / f"audit-{history}" / "bg-audit.json")]
        if verdicts_only:
            extra += ["--verdicts-only"]
        if controls_only:
            extra += ["--controls-only"]
        if exclude:
            extra += ["--exclude-conditions", ",".join(exclude)]
        if baseline:                             # (read folder, answers folder): the controls' recent-only replies
            extra += ["--baseline-units", rel(ctx.dir / baseline[0]), "--baseline-answers", rel(ctx.dir / baseline[1])]
        return ["experiments/z2/grade.py", "--history", history, "--units", rel(ctx.dir / read),
                "--answers", rel(ctx.dir / ans), *refs["questions"], *refs["ledger"], *extra, "--out", rel(out)]
    key = key or f"grade-{history}{repeat}"
    return FinalGrade(key, key.replace("-", " "), args, needs or ((ans,) + ((f"audit-{history}",) if audited else ())),
                      judge, waits, out_key=out_key)


def locomo_grade(key, *, units=None, answers_dir=None, out_key=None, judge="muse", exclude=(), stage_key=None):
    """LoCoMo graded the way memory papers grade it — Mem0's J, F1, BLEU-1 (experiments/locomo/grade.py)
    — plus the no-memory controls against ICE's recent-only replies (revision 5: NMH)."""
    rel = lambda path: str(Z._rel(path))
    ice_units, ice_answers = f"local-read-{key}", f"cloud-answers-{key}"
    units, answers_dir = units or ice_units, answers_dir or ice_answers
    sid = key.removeprefix("LOCOMO-")
    args = lambda ctx, out: ["experiments/locomo/grade.py", "--units", rel(ctx.dir / units),
                             "--answers", rel(ctx.dir / answers_dir),
                             "--occurrences", f"logs/final-locomo/{sid}/occurrences.json", "--out", rel(out),
                             "--no-memory-units", rel(ctx.dir / ice_units), "--no-memory-answers", rel(ctx.dir / ice_answers)] \
        + (["--exclude-conditions", ",".join(exclude)] if exclude else [])
    out_key = out_key or f"grade-{key}"
    stage_key = stage_key or out_key
    return FinalGrade(stage_key, stage_key.replace("-", " "), args, (), judge, out_key=out_key)


def beam_grade(key, judge="muse", *, units=None, answers_dir=None, out_key=None, exclude=(), stage_key=None):
    tier, cid = key.split("-")[1], key.split("-")[2]
    rel = lambda path: str(Z._rel(path))
    units, answers_dir = units or f"local-read-{key}", answers_dir or f"cloud-answers-{key}"
    args = lambda ctx, out: ["experiments/beam/grade.py", "--units", rel(ctx.dir / units),
                             "--answers", rel(ctx.dir / answers_dir),
                             "--asks", f"logs/final-beam/{tier}/{cid}/asks.json", "--out", rel(out)] \
        + (["--exclude-conditions", ",".join(exclude)] if exclude else [])
    out_key = out_key or f"grade-{key}"
    stage_key = stage_key or out_key
    return FinalGrade(stage_key, stage_key.replace("-", " "), args, (), judge, out_key=out_key)


class UpperBuild(Z.Stage):
    """Full-history prompts for one BEAM 500K-tier conversation (experiments/final/full_history.py),
    built for the chosen model's window; waits until UPPER_BOUND names it."""

    def __init__(self, key):
        super().__init__(key=f"upper-build-{key}", title=f"full-history prompts {key}", unit="files",
                         needs=(f"local-read-{key}",))
        self.history = key

    def out(self, ctx):
        return ctx.dir / f"upper-read-{self.history}"

    def missing(self, ctx):
        return [] if UPPER_BOUND["answerer"] and UPPER_BOUND["window"] else \
            ["UPPER_BOUND in experiments/final/run_final.py — the ≥ 256K-window model and its window (prereg §6)"]

    def total(self, ctx):
        return 1

    def done(self, ctx):
        return int(self.complete(ctx))

    def complete(self, ctx):
        summary = self.out(ctx) / "summary.json"
        return summary.exists() and json.loads(summary.read_text()).get("window") == UPPER_BOUND["window"]

    def run(self, ctx):
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            cmd = [sys.executable, "experiments/final/full_history.py", "--history", self.history,
                   "--read", str(Z._rel(ctx.dir / f"local-read-{self.history}")), "--out", str(Z._rel(self.out(ctx))),
                   "--window", str(UPPER_BOUND["window"])]
            return ctx.run_child(cmd, log_path), Z._tail(log_path)

        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


class Baseline(Z.Stage):
    """A published memory system, run in its own environment (experiments/final/baselines/
    run_baseline.py) — subclassed per dataset (LoCoMo only since 2026-10-28)."""

    BASE = ROOT / "experiments/final/baselines"
    SCRIPT = "run_baseline.py"                         # Z4's LSREP stages run lsrep.py (experiments/z4/run_z4.py)

    def out(self, ctx):
        return ctx.dir / self.key

    def run(self, ctx):
        import os
        log_path = ctx.dir / f"{self.key}.log"

        def attempt():
            cmd = ["uv", "run", "--no-sync", "--project", str(self.BASE), "python", str(self.BASE / self.SCRIPT),
                   self.phase, "--system", self.system, *self.args(ctx), "--out", str(self.out(ctx))]
            os.environ.setdefault("MEM0_TELEMETRY", "False")
            env_before = os.environ.get("UV_PROJECT_ENVIRONMENT")
            os.environ["UV_PROJECT_ENVIRONMENT"] = str(self.BASE / ".venv")
            try:
                return ctx.run_child(cmd, log_path), Z._tail(log_path)
            finally:
                if env_before is None:
                    os.environ.pop("UV_PROJECT_ENVIRONMENT", None)
                else:
                    os.environ["UV_PROJECT_ENVIRONMENT"] = env_before

        return Z.run_with_retries(ctx, self.key, attempt, lambda: self.done(ctx), lambda: self.complete(ctx))


class LoCoMoSearch(Baseline):
    """A memory system on one LoCoMo conversation: one store, every question searched. Nothing of
    ICE is read, so it runs before ICE's freeze (maintainer, 2026-10-31); a stop is safe anywhere
    (experiments/final/baselines/run_baseline.py: a half-ingested store is rebuilt, saved hits kept)."""

    phase = "search"

    def __init__(self, system, history):
        Z.Stage.__init__(self, key=f"local-baseline-search-{system}-{history}", title=f"baseline {system} {history} (search)",
                         unit="steps", estimate=30.0)        # a step: one session ingested or one question searched
        self.system, self.history = system, history

    def sessions(self):
        """The conversation's sessions as the memory system ingests them (run_baseline.originals_sessions)."""
        if not hasattr(self, "_sessions"):
            import importlib.util
            spec = importlib.util.spec_from_file_location("run_baseline", ROOT / "experiments/final/baselines/run_baseline.py")
            rb = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(rb)
            path = HISTORIES[self.history].path("originals")
            self._sessions = len(rb.originals_sessions(json.loads(path.read_text()))) if path.exists() else 0
        return self._sessions

    def total(self, ctx):
        return self.sessions() + HISTORIES[self.history].planned_asks

    def done(self, ctx):
        d = self.out(ctx) / "instances" / self.history
        if (d / "ingested.json").exists() or (d / "done.json").exists():
            ingested = self.sessions()
        else:
            progress = d / "ingest-progress.json"
            ingested = json.loads(progress.read_text())["sessions"] if progress.exists() else 0
        return ingested + len(list((d / "hits").glob("*.json")))

    def complete(self, ctx):
        return (self.out(ctx) / "instances" / self.history / "done.json").exists()

    def args(self, ctx):
        return ["--history", self.history]


class LoCoMoBaseline(LoCoMoSearch):
    """The search's saved hits placed in ICE's recent_only envelope for the same question — after
    FINAL's LoCoMo read (the frame the freeze may still change). Minutes; its units are answered."""

    phase = "wrap"

    def total(self, ctx):
        return HISTORIES[self.history].planned_asks

    def __init__(self, system, history):
        Z.Stage.__init__(self, key=f"local-baseline-{system}-{history}", title=f"baseline {system} {history} (wrap)",
                         needs=(f"local-read-{history}", f"local-baseline-search-{system}-{history}"),
                         unit="questions", estimate=1.0)
        self.system, self.history = system, history

    def done(self, ctx):
        return len(list((self.out(ctx) / "units" / self.system).glob("*.json")))

    def args(self, ctx):
        return ["--history", self.history, "--search", str(ctx.dir / f"local-baseline-search-{self.system}-{self.history}"),
                "--ice-units", str(ctx.dir / f"local-read-{self.history}")]


def amem_target():
    import importlib.util
    spec = importlib.util.spec_from_file_location("amem_vendor", ROOT / "experiments/final/baselines/vendor.py")
    vendor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vendor)
    return vendor.TARGET


def fetch_amem():
    import importlib.util
    spec = importlib.util.spec_from_file_location("amem_vendor", ROOT / "experiments/final/baselines/vendor.py")
    vendor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vendor)
    vendor.fetch()


def final_stages(limit=None):
    b_asks = ROOT / "logs/final-questions/B/asks.json"
    z2q = ROOT / "logs/z2-questions-final/B"

    def write_b_asks():
        from experiments.z2.read_passes import build_final_asks
        b_asks.parent.mkdir(parents=True, exist_ok=True)
        b_asks.write_text(json.dumps(build_final_asks(z2q / "split", z2q / "occurrences.json"), indent=1) + "\n")

    def export_beam():
        from experiments.beam.adapter import export
        export(ROOT / "logs/final-beam")

    def export_locomo():
        from experiments.locomo.adapter import export
        export(ROOT / "logs/final-locomo")

    def derive_synth():
        import subprocess
        subprocess.run([sys.executable, "experiments/synth/derive.py"], check=True, cwd=ROOT)

    from experiments.synth.derive import derived_paths
    out = [Once("prep-synth-derive", "synthetic derived files (regenerated, checked against pins)",
                derived_paths(), derive_synth),
           Once("prep-asks-B", "B's FINAL asks (sealed families)", [b_asks], write_b_asks,
                inputs=[z2q / "split/final-sealed.json", z2q / "occurrences.json"]),
           Once("prep-beam-export", f"BEAM export ({len(BEAM)} conversations)",
                [HISTORIES[k].path("asks") for k in BEAM], export_beam),
           Once("prep-locomo-export", "LoCoMo export (10 conversations)",
                [HISTORIES[k].path("asks") for k in LOCOMO], export_locomo),
           # FINAL revision 5: ~10 no-memory controls per conversation (cloud, minutes) — before the memory
           # systems' search (A-Mem's store lives in memory: a later control would re-ingest it)
           locomo_controls_stage(),
           Once("prep-amem-vendor", "A-Mem's pinned memory layer (AMEM.json)", [amem_target()], fetch_amem),
           *[SynthGenerate(s) for s in SYNTHETIC],
           *[synth_controls_stage(s) for s in SYNTHETIC if s != "S9"],
           *[WaitFor(f"prep-questions-{k}", f"questions {k} (Z2 S1-S6 chain + review)", HISTORIES[k].path("asks"))
             for k in PRIVATE if k != "B"]]
    local, cloud = [], []
    special_answers, special_grades = [], []      # revision 15: tier 2, appended after the main results
    replays, asks_of = {}, {}
    for k in PRIVATE + list(SYNTHETIC):
        h = HISTORIES[k]
        asks = asks_of[k] = b_asks if k == "B" else h.path("asks")
        replay = replays[k] = FinalReplay(k, limit)
        replay.needs = ((f"prep-generate-{k}",) if k in SYNTHETIC else ()) + (("prep-asks-B",) if k == "B" else ())
        read = FinalRead(k, asks, replay)
        if k in SYNTHETIC and k != "S9":
            read.needs = tuple(read.needs) + (f"prep-controls-{k}",)
        if k in AUDITED:
            inventory = Inventory(k, replay)
            read.needs = (replay.key, inventory.key) + tuple(n for n in read.needs if n.startswith("prep-"))
            local += [replay, inventory, read]
        else:
            local += [replay, read]
        cloud.append(answers(k, planned=max(1, h.planned_asks or 100) * 6))
    # Run-to-run variance (Z3 D11): S1 replayed a second time into its own store, read under the
    # main conditions and answered; its grades are compared with the first replay's.
    again = FinalReplay("S1", limit, repeat="-repeat")
    again.needs = ("prep-generate-S1",)
    local += [again, FinalRead("S1", HISTORIES["S1"].path("asks"), again, preset="final_main")]
    cloud.append(answers("S1", planned=600, repeat="-repeat"))
    for tier in BEAM_TIERS:
        keys = [k for k in BEAM if k.startswith(f"BEAM-{tier}-")]
        beam_replays = [FinalReplay(k, limit) for k in keys]
        rk, dk = f"local-replay-BEAM{tier}", f"local-read-BEAM{tier}"
        local += [Group(rk, f"replay BEAM {tier} ({len(keys)})", beam_replays, "turns", needs=("prep-beam-export",)),
                  Group(dk, f"read passes BEAM {tier}",
                        [FinalRead(k, HISTORIES[k].path("asks"), r) for k, r in zip(keys, beam_replays)], "contexts",
                        needs=(rk,))]
        cloud.append(Group(f"cloud-answers-BEAM{tier}", f"answers BEAM {tier}",
                           [tiered_answers(k, 60, BEAM_ANSWERED, tier="main") for k in keys], "answers", needs=(dk,)))
        special_answers.append(Group(f"cloud-answers-BEAM{tier}-special", f"answers BEAM {tier} (special)",
                                     [tiered_answers(k, 60, BEAM_ANSWERED, tier="special") for k in keys], "answers",
                                     needs=(dk,)))
    lk = sorted(LOCOMO)
    loco_replays = [FinalReplay(k, limit) for k in lk]
    local += [Group("local-replay-LOCOMO", f"replay LoCoMo ({len(lk)})", loco_replays, "turns", needs=("prep-locomo-export",)),
              Group("local-read-LOCOMO", "read passes LoCoMo",
                    [FinalRead(k, HISTORIES[k].path("asks"), r) for k, r in zip(lk, loco_replays)], "contexts",
                    needs=("local-replay-LOCOMO", "prep-locomo-controls"))]
    cloud.append(Group("cloud-answers-LOCOMO", "answers LoCoMo",
                       [tiered_answers(k, HISTORIES[k].planned_asks * len(LOCOMO_ANSWERED), LOCOMO_ANSWERED, tier="main")
                        for k in lk], "answers", needs=("local-read-LOCOMO",)))
    special_answers.append(Group("cloud-answers-LOCOMO-special", "answers LoCoMo (special)",
                                 [tiered_answers(k, HISTORIES[k].planned_asks * len(LOCOMO_ANSWERED), LOCOMO_ANSWERED,
                                                 tier="special") for k in lk], "answers", needs=("local-read-LOCOMO",)))
    for system in MEMORY_SYSTEMS:
        cloud.append(Group(f"cloud-answers-baseline-{system}-LOCOMO", f"answers baseline {system} LoCoMo",
                           [Z.Answers(f"baseline-{system}-{k}", key=f"cloud-answers-baseline-{system}-{k}",
                                      title=f"answers baseline {system} {k}", units_key=f"local-baseline-{system}-{k}",
                                      needs=(f"local-baseline-{system}-{k}",), planned=HISTORIES[k].planned_asks)
                            for k in lk], "answers", needs=(f"local-baseline-{system}-LOCOMO",)))
    local.append(LongMemEvalS())
    # The memory systems' ingest + search: no ICE in it, so it may run early, by name, in the GPU-free
    # weeks before the freeze (`run --only local-baseline-search-…`); last in the local order, so in
    # FINAL's own run an unfinished one resumes after ICE's local stages (maintainer, 2026-10-31).
    local += [Group(f"local-baseline-search-{system}-LOCOMO", f"baseline {system} LoCoMo (ingest + search)",
                    [LoCoMoSearch(system, k) for k in lk], "steps",
                    needs=("prep-locomo-export", "prep-locomo-controls") + (("prep-amem-vendor",) if system == "amem" else ()))
              for system in MEMORY_SYSTEMS]
    local += [Group(f"local-baseline-{system}-LOCOMO", f"baseline {system} LoCoMo (wrap in ICE's frame)",
                    [LoCoMoBaseline(system, k) for k in lk], "questions",
                    needs=("local-read-LOCOMO", f"local-baseline-search-{system}-LOCOMO"))
              for system in MEMORY_SYSTEMS]
    cloud.append(tiered_answers("lmes", 100 * len(LMES_ANSWERED), LMES_ANSWERED, tier="main", units_key="local-lmes"))
    special_answers.append(tiered_answers("lmes", 100 * len(LMES_ANSWERED), LMES_ANSWERED, tier="special",
                                          units_key="local-lmes"))

    # ── cloud: answers above, then audits, grading, the subset, the cross-family judge
    cloud += [FinalAudit(k, replays[k]) for k in AUDITED]
    ours = [(k, "") for k in PRIVATE + list(SYNTHETIC)] + [("S1", "-repeat")]
    cloud += [grade_stage(k, repeat=r, exclude=SPECIAL) for k, r in ours]
    # tier 2: their long-context answers already exist — a second pass grades only those
    special_grades += [grade_stage(k, repeat=r, key=f"grade-{k}{r}-special", out_key=f"grade-{k}{r}",
                                   needs=(f"cloud-answers-{k}{r}", f"grade-{k}{r}")) for k, r in ours]
    for tier in BEAM_TIERS:
        keys = [k for k in BEAM if k.startswith(f"BEAM-{tier}-")]
        cloud.append(Group(f"grade-BEAM{tier}", f"grade BEAM {tier}", [beam_grade(k, exclude=SPECIAL) for k in keys],
                           "calls", needs=(f"cloud-answers-BEAM{tier}",)))
        special_grades.append(Group(f"grade-BEAM{tier}-special", f"grade BEAM {tier} (special)",
                                    [beam_grade(k, stage_key=f"grade-{k}-special") for k in keys], "calls",
                                    needs=(f"cloud-answers-BEAM{tier}-special", f"grade-BEAM{tier}")))
    cloud.append(Group("grade-LOCOMO", "grade LoCoMo (Mem0's protocol)", [locomo_grade(k, exclude=SPECIAL) for k in lk],
                       "calls", needs=("cloud-answers-LOCOMO",)))
    special_grades.append(Group("grade-LOCOMO-special", "grade LoCoMo (special)",
                                [locomo_grade(k, stage_key=f"grade-{k}-special") for k in lk], "calls",
                                needs=("cloud-answers-LOCOMO-special", "grade-LOCOMO")))
    for system in MEMORY_SYSTEMS:
        cloud.append(Group(f"grade-baseline-{system}-LOCOMO", f"grade baseline {system} LoCoMo",
                           [locomo_grade(k, units=f"local-baseline-{system}-{k}", answers_dir=f"cloud-answers-baseline-{system}-{k}",
                                         out_key=f"grade-baseline-{system}-{k}")
                            for k in lk], "calls", needs=(f"cloud-answers-baseline-{system}-LOCOMO",)))
    lmes = lambda exclude: lambda ctx, out: ["experiments/z2/oracle.py", "grade", "--dataset", "s",
                                             "--units", str(Z._rel(ctx.dir / "local-lmes")), "--answers",
                                             str(Z._rel(ctx.dir / "cloud-answers-lmes")), "--out", str(Z._rel(out)),
                                             "--upstream-only"] + (["--exclude-conditions", ",".join(exclude)] if exclude else [])
    cloud.append(FinalGrade("grade-lmes", "grade LongMemEval-S", lmes(SPECIAL), ("cloud-answers-lmes",)))
    special_grades.append(FinalGrade("grade-lmes-special", "grade LongMemEval-S (special)", lmes(()),
                                     ("cloud-answers-lmes-special", "grade-lmes"), out_key="grade-lmes"))

    # ── tier 2, at the end of FINAL: the special cases' answers, the full-history upper bound, their grades
    cloud += special_answers
    upper = sorted(k for k in BEAM if k.split("-")[1] in UPPER_TIERS)
    cloud += [Group("upper-build-BEAM", "full-history prompts BEAM " + " + ".join(UPPER_TIERS),
                    [UpperBuild(k) for k in upper], "files",
                    needs=tuple(f"local-read-BEAM{t}" for t in UPPER_TIERS if t in BEAM_TIERS)),
              Group("upper-answers-BEAM", "full-history answers BEAM " + " + ".join(UPPER_TIERS),
                    [Z.Answers(k, key=f"upper-answers-{k}", title=f"full-history answers {k}", units_key=f"upper-read-{k}",
                               needs=(f"upper-build-{k}",), planned=20,
                               answerer=UPPER_BOUND["answerer"] or "unset-upper-bound-model") for k in upper],
                    "answers", needs=("upper-build-BEAM",)),
              Group("upper-grade-BEAM", "grade full history BEAM " + " + ".join(UPPER_TIERS),
                    [beam_grade(k, units=f"upper-read-{k}", answers_dir=f"upper-answers-{k}", out_key=f"upper-grade-{k}")
                     for k in upper], "calls", needs=("upper-answers-BEAM",))]
    cloud += special_grades
    # ── post-FINAL exploratory (PUBLISHING 2026-11-16): LongMemEval-S with the memory-use sentence —
    # not pre-registered, outside revision 15's tiers (`explore-` keys), its own folders
    cloud += [RelevanceUnits(),
              FinalAnswers("lmes-instr", key="explore-lmes-instr-answers",
                           title="answers LongMemEval-S + memory-use sentence (exploratory)",
                           units_key=RelevanceUnits.KEY, needs=(RelevanceUnits.KEY,), planned=100,
                           conditions=("instr_relevance",)),
              FinalGrade("explore-lmes-instr-grade", "grade LongMemEval-S + memory-use sentence (exploratory)",
                         lambda ctx, out: ["experiments/z2/oracle.py", "grade", "--dataset", "s",
                                           "--units", str(Z._rel(ctx.dir / RelevanceUnits.KEY)),
                                           "--answers", str(Z._rel(ctx.dir / "explore-lmes-instr-answers")),
                                           "--out", str(Z._rel(out)), "--upstream-only"],
                         ("explore-lmes-instr-answers",))]
    # ── tier 4, after Z4: the second-model checks
    subset = lambda ctx, out: ["experiments/final/cloud_subset.py", "--run", str(Z._rel(ctx.dir)),
                               "--answerer", SUBSET_ANSWERER]
    cloud.append(SubsetStage("subset", f"cloud-answerer subset ({SUBSET_ANSWERER})", subset,
                             tuple(f"grade-{h}" for h in SUBSET)))
    for h in SUBSET:
        for side, ans in (("main", f"cloud-answers-{h}"), ("subset", f"subset-answers-{h}")):
            cloud.append(grade_stage(h, judge=CROSS_JUDGE or "unset-cross-judge", units=f"subset-read-{h}",
                                     answers_dir=ans, key=f"crossjudge-{h}-{side}", verdicts_only=True,
                                     needs=("subset",), waits=lambda: [] if CROSS_JUDGE else
                                     ["CROSS_JUDGE in experiments/final/run_final.py — the fresh non-Meta judge "
                                      "(local:<model> or a cloud role; pre-registration revision 20)"]))
    # ── post-FINAL: the claim re-check (ROADMAP sca-rerun; pre-registration revision 22)
    cloud += recheck_stages()
    # ── post-FINAL exploratory: ICE answered fully locally (Nemotron), graded by Muse
    cloud += local_answer_stages()
    cloud += locomo_short_stages()
    cloud += locomo_short_stages("zep")
    cloud += locomo_4omini_dry() + locomo_short_stages("zep4omini", answerer="gpt4omini")
    cloud += local_2k_stages(replays, asks_of)
    cloud += official_stages()
    mini = locomo_41mini_stages()                # order agreed 2026-12-02: GPT-4.1-mini, LongMemEval's official
    cloud += lme_muse_stages()[:1] + mini[:2] + lme_muse_stages()[1:] + mini[2:]     # judge, then Muse's LoCoMo J
    cloud += cloud_2k_stages()
    local += real_stages(limit)                   # revision 36: the add-on's six people
    cloud += dated_stages()                       # revision 33: run when the maintainer says
    cloud += everyday_stages()
    # muse_official_stages(): revision 37, WITHDRAWN 2026-12-03, run by mistake 2026-12-08; kept and labelled, and
    # guarded (ICE_RUN_WITHDRAWN=1) so it cannot start by accident again
    cloud += official_dated_stages() + muse_official_stages()
    cloud += lsrep4p_stages()                     # revision 38: four points and vector 30K (built, not run)
    cloud += real_cloud_stages()                  # revisions 36 + 38: the six people after their reads (built, not run)
    cloud += ice_2k_stages()                      # ICE 2K for the four points and the six, rebuilt (2026-12-08)
    cloud += vector_control_stages()              # vector on the six's controls + everyday asks (2026-12-08)
    cloud += later_cloud_stages()                 # the LATER cloud group: 2K kinds, then the controls (2026-12-12)
    cloud += v30k_stages()                        # vector 30K, every question set: LAST of everything (2026-12-06)
    return (out + local + cloud + paper1_stages()  # paper 1's revision table: local GPU, after Graphiti (2026-12-12)
            + local_speed_stages()                # P20's backend: the 20-question speed test (2026-12-13)
            + p20_answer_stages()                 # P20's answers, after the speed test chose the answerer
            + mini_judge_test_stages()            # revision 41: which mini judge grades P20 (2026-12-16)
            + search_unit_stages()                # reviewers' question: exchanges, windows, a reranker (2026-12-16)
            + parts_real_stages()                 # ICE's simpler versions on the six people, evidence only (2026-12-17)
            + parts_fix_stages()[:6]              # ICE without its reranker, always fetched, where it returned nothing: six (2026-12-19)
            + [PartsLme()]                        # ICE's parts on LongMemEval, evidence only (2026-12-19)
            + parts_locomo_stages()               # the same on the ten LoCoMo conversations, evidence only (2026-12-19)
            + parts_fix_stages()[6:]              # and LoCoMo's always-fetched reads, after its parts reads
            + review1_stages()                    # paper 2's first review: meaning without reranker, paraphrase, one part added (2026-12-19)
            + cheap_test_stages()                 # the deferred runs' cheap answerer and judge test (2026-12-20)
            + deferred_stages()                   # the deferred answered runs within the budget (2026-12-20)
            + [s for s in answers_only_stages() if s.key.startswith("ans-")]   # the same, answers only (2026-12-20)
            + verdict_stages()                    # right/wrong grades, GLM low (2026-12-20)
            + last_stages()                       # the last six-people runs: 2K pair, no-memory floor, controls (2026-12-20)
            + second_model_stages()               # revisions 41-43: two answering models under one judge (2026-12-16)
            + p20_grade_stages()                  # P20's too-long prompts again (local), then its grades (cloud, LATER)
            + [ThermalCheck(m) for m in ("runmode", "everyday")]   # the laptop heat check (2026-12-13)
            + classifier_reread_stages()          # the author's histories read with retrained classifier heads, evidence only (2026-12-20)
            + vector_rerank_2k_stages())          # plain vector search + ICE's reranker at 2K, answered and graded (2026-12-20)


if __name__ == "__main__":
    raise SystemExit(Z.main(final_stages, run_dir=lambda name: ROOT / "logs" / f"final-run-{name}", prog="run_final.py",
                            description=__doc__.split("\n\n")[0], runs="logs/final-run-<name>"))
