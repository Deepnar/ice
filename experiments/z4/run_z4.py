"""Z4 runner: Graphiti, Mem0 and A-Mem through LSREP (docs/specs/Z4_LSREP_MEMORY_SYSTEMS.md).

Runs after FINAL's local phase, from main once this branch is merged: it reads FINAL's inputs and,
for the answer prompt, FINAL's read folders (logs/final-run-main/local-read-<h>: the recent_only
frame). Per system and history: a local search stage (experiments/final/baselines/lsrep.py search —
ingest one exchange at a time, search at each checkpoint — in the baselines' own environment), a
local wrap stage (needs FINAL's read of that history), then cloud answers and grades on FINAL's path.
One system through every history before the next; within a system, the shortest history first, so
a failure shows early and cheaply.

Every search stage streams the Ollama server's log into <stage>.ollama.log while it runs and counts
the requests Ollama logged as cut (`truncated = 1`) into <stage>.cuts.json — Ollama cuts an
over-window prompt silently, and its journal here keeps only ~30 minutes.

    uv run --no-sync python experiments/z4/run_z4.py run --name main
    uv run --no-sync python experiments/z4/run_z4.py status --name main --watch
    uv run --no-sync python experiments/z4/run_z4.py run --name trial --limit 50 \\
        --only prep-z4-model,local-z4-search-mem0-S3,local-z4-wrap-mem0-S3     # the slice trial
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import run_final as F  # noqa: E402
from experiments.z2 import run_z2 as Z  # noqa: E402
from experiments.z2.histories import HISTORIES, SYNTHETIC  # noqa: E402

SYSTEMS = ("mem0", "amem", "graphiti")                 # LoCoMo's ingest: 3.0 h, 6.0 h, 6.5 h
HISTORY_ORDER = tuple(sorted(F.PRIVATE + list(SYNTHETIC), key=lambda h: HISTORIES[h].turns))
FINAL_RUN = ROOT / "logs/final-run-main"
BASE_MODEL, Z4_MODEL, WINDOW = "gemma4:e4b", "gemma4-e4b-z4", 131_072     # lsrep.py's; a test checks they agree
# LSREP's grader (experiments/z2/grade.py) judges a system's answers, and its pieces through their own
# source turns (SEMANTIC_CONDITIONS). The whole grader has not yet run on a system's units: grading
# waits until the slice trial has shown it does, every phase — then set True here.
# Checked 2026-11-22 on the slice (S3, --limit 50): all three systems graded every phase — judge calls
# = planned (30/41/29, 0 errors), the system's own condition graded, the memory check on its own
# fragments (8/8 questions each), controls against FINAL's recent-only replies.
GRADE_CHECKED = True
CUT, REQUEST = re.compile(r"truncated = 1\b"), re.compile(r"slot\s+release:")


def asks_path(history):
    """The asks file FINAL read for the history (B's sealed FINAL asks; the rest as registered; the six people: both
    question sets together, revision 38)."""
    if history in F.REAL:
        return ROOT / f"logs/final-fourpoint/{history}/asks-union.json"
    return ROOT / "logs/final-questions/B/asks.json" if history == "B" else HISTORIES[history].path("asks")


def searched(history, limit=None):
    """The asks a system searches (questions and no-memory controls), within a slice if any."""
    path = asks_path(history)
    if not path.exists():
        return []
    return [a for a in json.loads(path.read_text()) if a.get("kind") in ("question", "control")
            and (not limit or a["checkpoint_turn"] <= limit)]


def model_window():
    """The Z4 tag's num_ctx as Ollama reports it, or None when the tag does not exist."""
    out = subprocess.run(["ollama", "show", "--parameters", Z4_MODEL], capture_output=True, text=True)
    if out.returncode:
        return None
    return next((int(line.split()[1]) for line in out.stdout.splitlines() if line.startswith("num_ctx")), None)


class ModelTag(Z.Stage):
    """FINAL's background model under its own tag with its full window (same weights, one manifest)."""

    def __init__(self):
        super().__init__(key="prep-z4-model", title=f"Ollama tag {Z4_MODEL} (num_ctx {WINDOW})", unit="tags")

    def total(self, ctx):
        return 1

    def done(self, ctx):
        return int(self.complete(ctx))

    def complete(self, ctx):
        return model_window() == WINDOW

    def run(self, ctx):
        ctx.dir.mkdir(parents=True, exist_ok=True)
        modelfile = ctx.dir / "Modelfile.z4"
        modelfile.write_text(f"FROM {BASE_MODEL}\nPARAMETER num_ctx {WINDOW}\n")
        subprocess.run(["ollama", "create", Z4_MODEL, "-f", str(modelfile)], check=False)
        return "done" if self.complete(ctx) else "stuck"


class Z4Search(F.Baseline):
    """One system on one LSREP history: ingest + every checkpoint's searches. No ICE output is read."""

    SCRIPT, phase = "lsrep.py", "search"

    def __init__(self, system, history, limit=None):
        Z.Stage.__init__(self, key=f"local-z4-search-{system}-{history}", title=f"Z4 {system} {history} (ingest + search)",
                         needs=("prep-z4-model",) + (("prep-amem-vendor",) if system == "amem" else ()),
                         unit="steps", estimate=30.0)          # a step: one exchange ingested or one ask searched
        self.system, self.history, self.limit = system, history, limit

    def exchanges(self):
        return min(HISTORIES[self.history].turns, self.limit or HISTORIES[self.history].turns)

    def total(self, ctx):
        return self.exchanges() + len(searched(self.history, self.limit))

    def done(self, ctx):
        d = self.out(ctx) / "instances" / self.history
        if (d / "done.json").exists():
            return self.total(ctx)
        progress = d / "ingest-progress.json"
        return (json.loads(progress.read_text())["turn"] if progress.exists() else 0) + len(list((d / "hits").glob("*.json")))

    def complete(self, ctx):
        return (self.out(ctx) / "instances" / self.history / "done.json").exists()

    def missing(self, ctx):
        return [str(Z._rel(p)) for p in (asks_path(self.history), HISTORIES[self.history].path("originals")) if not p.exists()]

    def args(self, ctx):
        return ["--history", self.history, "--asks", str(asks_path(self.history))] + \
            (["--limit", str(self.limit)] if self.limit else [])

    def run(self, ctx):
        """The search, with the Ollama server's log streamed beside it and its cuts counted, and every
        model request through this stage's own token recorder (experiments/z4/token_recorder.py):
        <key>.tokens.jsonl, one line per request, and <key>.tokens.json, its totals. The server log
        holds every lane's requests; the recorder's lines are this stage's alone."""
        from experiments.z4 import token_recorder
        ctx.dir.mkdir(parents=True, exist_ok=True)
        log = ctx.dir / f"{self.key}.ollama.log"
        lines = ctx.dir / f"{self.key}.tokens.jsonl"
        recorder = subprocess.Popen([sys.executable, str(ROOT / "experiments/z4/token_recorder.py"), "--out", str(lines)],
                                    stdout=subprocess.PIPE, text=True)
        port = recorder.stdout.readline().strip()
        if not port.isdigit():
            recorder.kill()
            raise RuntimeError(f"token recorder did not start (said {port!r})")
        os.environ["Z4_OLLAMA"] = f"http://127.0.0.1:{port}"     # lsrep.py points its system here
        if self.history in F.REAL:                               # revision 38: every session end's store kept
            os.environ["Z4_KEEP_CHECKPOINTS"] = "1"
        with open(log, "a") as sink:
            tail = subprocess.Popen(["journalctl", "-u", "ollama", "-f", "-o", "cat", "--since", "now"],
                                    stdout=sink, stderr=subprocess.STDOUT)
            try:
                return super().run(ctx)
            finally:
                os.environ.pop("Z4_OLLAMA", None)
                os.environ.pop("Z4_KEEP_CHECKPOINTS", None)
                tail.terminate()
                tail.wait(timeout=30)
                recorder.terminate()
                recorder.wait(timeout=30)
                count_cuts(log, ctx.dir / f"{self.key}.cuts.json")
                token_recorder.summary(lines, ctx.dir / f"{self.key}.tokens.json")


def count_cuts(log, out):
    """Requests Ollama finished, and those it logged as cut, over the stage's whole log."""
    requests = cuts = 0
    with open(log, errors="replace") as handle:
        for line in handle:
            if REQUEST.search(line):
                requests += 1
                cuts += bool(CUT.search(line))
    out.write_text(json.dumps(dict(requests=requests, cut=cuts, log=log.name)) + "\n")
    if cuts:
        print(f"WARNING: {out.stem}: Ollama logged {cuts} of {requests} requests as cut", file=sys.stderr, flush=True)
    return cuts


class Z4Ingest(Z4Search):
    """Ingest only, the store kept at EVERY session end (maintainer 2026-12-07: ingest once, then read): lsrep.py
    `search` given no asks, with Z4_KEEP_CHECKPOINTS. Needs no question, so it starts before a history's questions."""

    def __init__(self, system, history):
        Z.Stage.__init__(self, key=f"local-z4-ingest-{system}-{history}", title=f"Z4 {system} {history} (ingest, every session kept)",
                         needs=("prep-z4-model",) + (("prep-amem-vendor",) if system == "amem" else ()),
                         unit="steps", estimate=30.0)
        self.system, self.history, self.limit = system, history, None

    def total(self, ctx):
        return self.exchanges()

    def missing(self, ctx):
        p = HISTORIES[self.history].path("originals")
        return [] if p.exists() else [str(Z._rel(p))]

    def args(self, ctx):
        empty = ctx.dir / "z4-no-asks.json"
        if not empty.exists():
            empty.parent.mkdir(parents=True, exist_ok=True)
            empty.write_text("[]\n")
        return ["--history", self.history, "--asks", str(empty)]

    def run(self, ctx):
        os.environ["Z4_KEEP_CHECKPOINTS"] = "1"         # Z4Search.run sets it for the six only; an ingest keeps always
        return super().run(ctx)


class Z4KeptSearch(F.Baseline):
    """A history's asks searched on the stores Z4Ingest kept, each at its own checkpoint (lsrep.py search-kept)."""

    SCRIPT, phase = "lsrep.py", "search-kept"

    def __init__(self, system, history, key, asks, needs):
        Z.Stage.__init__(self, key=key, title=f"Z4 {system} {history} (search the kept stores)", needs=needs,
                         unit="questions", estimate=5.0)
        self.system, self.history, self.asks = system, history, asks

    def total(self, ctx):
        return len(json.loads(self.asks.read_text())) if self.asks.exists() else 0

    def done(self, ctx):
        return len(list((self.out(ctx) / "instances" / self.history / "hits").glob("*.json")))

    def complete(self, ctx):
        return (self.out(ctx) / "instances" / self.history / "done.json").exists()

    def missing(self, ctx):
        # FINAL's prep stages belong to another runner (run_final.py), whose state this runner does not read: their
        # files are the gate. The six: the asks AND the four points' key check (walk-audit.json) done.
        need = [self.asks] + ([ROOT / f"logs/final-fourpoint/{self.history}/walk-audit.json"] if self.history in F.REAL else [])
        return [str(Z._rel(p)) for p in need if not p.exists()]

    def args(self, ctx):
        return ["--history", self.history, "--asks", str(self.asks),
                "--ingest", str(ctx.dir / f"local-z4-ingest-{self.system}-{self.history}")]


class Z4Wrap(F.Baseline):
    """The saved hits in FINAL's recent_only frame for the same ask, as read units (minutes)."""

    SCRIPT, phase = "lsrep.py", "wrap"

    def __init__(self, system, history, limit=None):
        Z.Stage.__init__(self, key=f"local-z4-wrap-{system}-{history}", title=f"Z4 {system} {history} (wrap in FINAL's frame)",
                         needs=(f"local-z4-search-{system}-{history}",), unit="questions", estimate=1.0)
        self.system, self.history, self.limit = system, history, limit

    def read(self):
        return FINAL_RUN / f"local-read-{self.history}"

    def total(self, ctx):
        return len(searched(self.history, self.limit))

    def done(self, ctx):
        return len(list((self.out(ctx) / "units" / self.system).glob("*.json")))

    def complete(self, ctx):
        return (self.out(ctx) / "instances" / self.history / "done.json").exists()

    def missing(self, ctx):
        units = self.read() / "units" / "recent_only"
        return [] if units.exists() else [f"{Z._rel(units)} (FINAL's read of {self.history})"]

    def args(self, ctx):
        return ["--history", self.history, "--asks", str(asks_path(self.history)),
                "--search", str(ctx.dir / f"local-z4-search-{self.system}-{self.history}"),
                "--ice-units", str(self.read())] + (["--limit", str(self.limit)] if self.limit else [])


def grade(system, history, limit=None, tag="", occurrences=None, real=False, verdicts=False):
    """grade.py on a system's answers, with the history's own references — no ICE replay or audit.
    A slice (*limit*) is the trial GRADE_CHECKED waits for, so it grades; the full run waits. *tag* "4p": the four
    points' asks (revision 38), graded against their own keys (*occurrences*). *real*: one of the six people, whose
    FINAL read and answers are `local-read-real-<k>` / `cloud-answers-real-<k>` (there is no `cloud-answers-<k>`): the
    grade waits until those answers are finished, since its controls compare with their recent-only replies.
    *verdicts*: right or wrong only, no claim check and no controls, into its own folder (revision 40)."""
    rel = lambda path: str(Z._rel(path))
    refs = dict(F.references(history))
    if occurrences:
        refs["questions"] = ["--occurrences", rel(occurrences)]
    units, answers = f"local-z4-wrap{tag}-{system}-{history}", f"cloud-answers-z4{tag}-{system}-{history}"
    base = "real-" if real else ""

    def args(ctx, out):
        return ["experiments/z2/grade.py", "--history", history, "--units", rel(ctx.dir / units),
                "--answers", rel(ctx.dir / answers), *refs["questions"], *refs["ledger"],
                "--no-ranking", "--primary", system, *(["--verdicts-only"] if verdicts else []),
                # the no-memory controls: compared with FINAL's recent-only replies, as ICE's are
                "--baseline-units", rel(FINAL_RUN / f"local-read-{base}{history}"),
                "--baseline-answers", rel(FINAL_RUN / f"cloud-answers-{base}{history}"), "--out", rel(out)]

    def waits():
        out = [] if GRADE_CHECKED or limit else \
            ["GRADE_CHECKED in experiments/z4/run_z4.py — grade.py shown on a non-ICE condition by a slice trial"]
        status = FINAL_RUN / f"cloud-answers-{base}{history}" / "status.json"
        if real and not (status.exists() and json.loads(status.read_text()).get("finished")):
            out.append(f"{rel(status)} finished (FINAL's six-people answers: the controls' recent-only replies)")
        return out
    kind = "verdict" if verdicts else "grade"
    return F.FinalGrade(f"{kind}-z4{tag}-{system}-{history}", f"{kind} Z4{tag} {system} {history}", args, (answers,),
                        waits=waits)


def z4_verdict_stages():
    """Revision 40: the memory systems at the four points and on the six people graded right or wrong only (the same
    judge prompt as the full grade, without its claim check). Mem0's six histories already graded in full are left out."""
    six = [grade(s, k, occurrences=ROOT / f"logs/final-fourpoint/{k}/occurrences-union.json", real=True, verdicts=True)
           for s in SYSTEMS for k in F.REAL]
    points = [grade(s, h, tag="4p", occurrences=ROOT / f"logs/final-fourpoint/{h}/occurrences.json", verdicts=True)
              for s in SYSTEMS for h in F.FOURPOINT if (s, h) not in POINTS_FULLY_GRADED]
    return six + points


# Revision 38: Mem0, A-Mem and Graphiti at the four points of the old histories, from stores rebuilt as they stood
# there (experiments/final/baselines/points.py), used only where the rebuild returns FINAL's saved searches.
POINTS_MATCH = 0.98                     # share of FINAL's saved pieces the rebuilt stores must return identically
# Accepted under the bar by the maintainer (2026-12-08): Mem0 S5 returns 0.975 (1209 of 1240 pieces), 0.5 points short.
POINTS_ACCEPTED = {("mem0", "S5")}
POINTS_FULLY_GRADED = {("mem0", h) for h in ("A", "B", "ICE2", "LAP", "S1", "SW")}      # before the provider changed, 16 Dec


class Z4PointsVerify(F.Baseline):
    """The rebuilt store at every FINAL checkpoint with saved searches: the same hits?"""

    SCRIPT, phase = "points.py", "verify"

    def __init__(self, system, history):
        Z.Stage.__init__(self, key=f"local-z4-verify-{system}-{history}", title=f"Z4 {system} {history}: rebuilt stores checked",
                         needs=(f"local-z4-search-{system}-{history}",), unit="files", estimate=60.0)
        self.system, self.history = system, history

    def total(self, ctx):
        return 1

    def done(self, ctx):
        return int((self.out(ctx) / "verify.json").exists())

    def complete(self, ctx):
        return self.done(ctx) == 1

    def args(self, ctx):
        return ["--history", self.history]


class Z4PointsSearch(F.Baseline):
    """The four points' asks searched on the store rebuilt at each point."""

    SCRIPT, phase = "points.py", "search"

    def __init__(self, system, history):
        Z.Stage.__init__(self, key=f"local-z4-search4p-{system}-{history}", title=f"Z4 {system} {history}: four points",
                         needs=(f"local-z4-verify-{system}-{history}",), unit="questions", estimate=20.0)
        self.system, self.history = system, history      # FINAL's prep-4p-<h> (another runner): gated by asks.json

    def asks(self):
        return ROOT / f"logs/final-fourpoint/{self.history}/asks.json"

    def total(self, ctx):
        return len(json.loads(self.asks().read_text())) if self.asks().exists() else 0

    def done(self, ctx):
        return len(list((self.out(ctx) / "instances" / self.history / "hits").glob("*.json")))

    def complete(self, ctx):
        return (self.out(ctx) / "instances" / self.history / "done.json").exists()

    def missing(self, ctx):
        v = ctx.dir / f"local-z4-verify-{self.system}-{self.history}" / "verify.json"
        if not v.exists():
            return [f"{Z._rel(v)} (the rebuild check)"]
        r = json.loads(v.read_text())
        share = r["identical_pieces"] / max(1, r["pieces"])
        if (self.system, self.history) in POINTS_ACCEPTED:
            return []
        return [] if share >= POINTS_MATCH else [f"rebuilt {self.system} {self.history} returns {share:.3f} of FINAL's pieces (< {POINTS_MATCH}): not used"]

    def args(self, ctx):
        return ["--history", self.history, "--asks", str(self.asks())]


class Z4PointsWrap(Z4Wrap):
    """The four points' hits in FINAL's recent_only frame, from the four points' own read (local-read-4p-<h>)."""

    def __init__(self, system, history):
        Z.Stage.__init__(self, key=f"local-z4-wrap4p-{system}-{history}", title=f"Z4 {system} {history}: four points wrapped",
                         needs=(f"local-z4-search4p-{system}-{history}",), unit="questions", estimate=1.0)
        # FINAL's local-read-4p-<h> belongs to another runner: Z4Wrap.missing() gates on its recent_only units instead
        self.system, self.history, self.limit = system, history, None

    def read(self):
        return FINAL_RUN / f"local-read-4p-{self.history}"

    def asks(self):
        return ROOT / f"logs/final-fourpoint/{self.history}/asks.json"

    def total(self, ctx):
        return len(json.loads(self.asks().read_text())) if self.asks().exists() else 0

    def args(self, ctx):
        return ["--history", self.history, "--asks", str(self.asks()),
                "--search", str(ctx.dir / f"local-z4-search4p-{self.system}-{self.history}"), "--ice-units", str(self.read())]


def z4_points_stages():
    local, cloud = [], []
    for system in SYSTEMS:
        for h in F.FOURPOINT:
            wrap = Z4PointsWrap(system, h)
            if system == "graphiti":
                # Graphiti's past stores cannot be rebuilt from its final graph (it edits old facts as later episodes
                # arrive; S3: 73.5% of pieces < 0.98). Kept at the END, if time allows (maintainer 2026-12-07): ingested
                # again with every session's store kept, and the four points searched on those real stores.
                ingest = Z4Ingest(system, h)
                local += [Z4PointsVerify(system, h), ingest,
                          Z4KeptSearch(system, h, f"local-z4-search4p-{system}-{h}", ROOT / f"logs/final-fourpoint/{h}/asks.json",
                                       needs=(ingest.key,)), wrap]
            else:
                local += [Z4PointsVerify(system, h), Z4PointsSearch(system, h), wrap]
            cloud += [Z.Answers(f"z4-{system}-{h}", key=f"cloud-answers-z44p-{system}-{h}", title=f"answers Z4 four points {system} {h}",
                                units_key=wrap.key, needs=(wrap.key,), planned=200),
                      grade(system, h, tag="4p", occurrences=ROOT / f"logs/final-fourpoint/{h}/occurrences.json")]
    return local + cloud


def z4_real_stages():
    """The six people (revisions 36 + 38) through each system from scratch: ingested once with every session end's
    store kept (no question needed, so it starts at once), then both question sets searched on those kept stores
    once the person's questions are reviewed and prepped (maintainer 2026-12-07: ingest once, then read)."""
    local, cloud = [], []
    for system in SYSTEMS:
        for k in F.REAL:
            ingest, wrap = Z4Ingest(system, k), Z4Wrap(system, k)
            search = Z4KeptSearch(system, k, f"local-z4-search-{system}-{k}", asks_path(k), needs=(ingest.key,))
            local += [ingest, search, wrap]
            cloud += [Z.Answers(f"z4-{system}-{k}", key=f"cloud-answers-z4-{system}-{k}", title=f"answers Z4 {system} {k}",
                                units_key=wrap.key, needs=(wrap.key,), planned=max(1, len(searched(k)))),
                      grade(system, k, occurrences=ROOT / f"logs/final-fourpoint/{k}/occurrences-union.json", real=True)]
    return local + cloud


def z4_stages(limit=None):
    out = [ModelTag(), F.Once("prep-amem-vendor", "A-Mem's pinned memory layer (AMEM.json)",
                              [F.amem_target()], F.fetch_amem)]
    local, cloud = [], []
    for system in SYSTEMS:
        for h in HISTORY_ORDER:
            search, wrap = Z4Search(system, h, limit), Z4Wrap(system, h, limit)
            local += [search, wrap]
            cloud += [Z.Answers(f"z4-{system}-{h}", key=f"cloud-answers-z4-{system}-{h}",
                                title=f"answers Z4 {system} {h}", units_key=wrap.key, needs=(wrap.key,),
                                planned=max(1, len(searched(h, limit)))),
                      grade(system, h, limit)]
    return out + local + cloud + z4_points_stages() + z4_real_stages() + z4_verdict_stages()


# Lanes (2026-11-22): each system's histories in two halves of near-equal turns (3,418 and 3,451 of
# 6,869), so two lanes of one system — or of two systems — share the GPU. `run --name main --lane
# mem0_a` with no --only runs that lane's local stages (search + wrap), shortest history first. One
# runner without a lane does the preparation first (prep-z4-model, prep-amem-vendor).
HALVES = (("S4", "S7", "S5", "S8", "S2", "A", "SW"), ("B", "S9", "S1", "ICE2", "S6", "S3", "LAP"))
LANES = {f"{system}_{side}": (system, half) for system in SYSTEMS for side, half in zip("ab", HALVES)}


def lane_keys(lane):
    system, histories = LANES[lane]
    return [f"local-z4-{kind}-{system}-{h}" for h in HISTORY_ORDER if h in histories for kind in ("search", "wrap")]


def with_lane_stages(argv):
    """`--lane <one of LANES>` without --only: that lane's stages."""
    if "--lane" in argv and "--only" not in argv:
        lane = argv[argv.index("--lane") + 1]
        if lane in LANES:
            return argv + ["--only", ",".join(lane_keys(lane))]
    return argv


if __name__ == "__main__":
    sys.argv = with_lane_stages(sys.argv)
    raise SystemExit(Z.main(z4_stages, run_dir=lambda name: ROOT / "logs" / f"z4-run-{name}", prog="run_z4.py",
                            description=__doc__.split("\n\n")[0], runs="logs/z4-run-<name>"))
