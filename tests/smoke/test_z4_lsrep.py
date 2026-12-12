"""Z4 (docs/specs/Z4_LSREP_MEMORY_SYSTEMS.md): a memory system through LSREP's checkpoint loop —
a question at checkpoint T sees exchanges 1..T only; a stop anywhere (mid-ingest, mid-snapshot)
resumes with every exchange in the store exactly once and the same hits; a skip is recorded, an
outage stops; the wrap finds ICE's units by the read pass's own names. Fake systems, no model."""

import asyncio
import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from experiments.z2 import read_passes as R
from experiments.z2.clock import table

BASE = Path("experiments/final/baselines")
sys.path.insert(0, str(BASE))
spec = importlib.util.spec_from_file_location("lsrep", BASE / "lsrep.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
B = L.B


class Stop(BaseException):
    """A kill mid-run: not an error the loop may retry."""


FAIL = {}                                        # sid -> "stop" (a crash) | "bad" (the system rejects it)


def check(sid):
    kind = FAIL.get(sid)
    if kind == "stop":
        FAIL.pop(sid)                            # a crash happens once; the rerun gets past it
        raise Stop(sid)
    if kind == "bad":
        raise ValueError(f"cannot ingest {sid}")


class FakeDisk:
    """A store on disk: the exchanges it holds, in order (a duplicate would show)."""

    def __init__(self, store):
        self.f = store / "log.json"

    async def setup(self):
        return None

    def held(self):
        return json.loads(self.f.read_text()) if self.f.exists() else []

    async def add(self, when, sid, msgs):
        check(sid)
        self.f.write_text(json.dumps(self.held() + [sid]))

    async def search(self, question):            # pieces, each with the exchange it came from
        return [dict(text=sid, source_turns=[L.turn_of(sid)]) for sid in self.held()]

    async def close(self):
        return None


class FakeMem(FakeDisk):
    """A store in memory, saved through save_state / load_state."""

    def __init__(self, store):
        self.log = []

    def held(self):
        return list(self.log)

    async def add(self, when, sid, msgs):
        check(sid)
        self.log.append(sid)

    def save_state(self, d):
        d.mkdir(parents=True, exist_ok=True)
        (d / "state.json").write_text(json.dumps(self.log))

    def load_state(self, d):
        self.log = json.loads((d / "state.json").read_text())


def history():
    """Nine exchanges in three sessions a day apart (source clock): checkpoints 3, 6, 9."""
    t0 = datetime(2024, 1, 1, 9, tzinfo=timezone.utc)
    rows = [dict(turn_number=i + 1, prompt=f"q{i + 1}", response=f"a{i + 1}", timestamp_provenance="synthetic_plan",
                 timestamp=(t0 + timedelta(days=i // 3, minutes=3 * (i % 3))).isoformat()) for i in range(9)]
    asks = [dict(id=f"f{t}@{t}#0", checkpoint_turn=t, question=f"what by {t}?", kind="question") for t in (3, 6, 9)]
    asks.append(dict(id="ctl@6", checkpoint_turn=6, question="hello", kind="control"))
    return rows, asks


@pytest.fixture
def fakes(monkeypatch):
    monkeypatch.setitem(L.SYSTEMS, "fakedisk", FakeDisk)
    monkeypatch.setitem(L.SYSTEMS, "fakemem", FakeMem)
    monkeypatch.setattr(L, "IN_MEMORY", {"fakemem"})
    monkeypatch.setattr(L, "RETRIES", (0, 0, 0))
    monkeypatch.setattr(L, "ollama_up", lambda: True)
    monkeypatch.setattr(B, "LLM_MODEL", B.LLM_MODEL)  # search() sets it; restored after
    FAIL.clear()
    yield
    FAIL.clear()


def run(system, out, rows, asks):
    asyncio.run(L.search(system, "H", rows, asks, out, check_model=False))


def hits(out):
    return {p.stem: json.loads(p.read_text())["memories"] for p in sorted((out / "instances/H/hits").glob("*.json"))}


def held(system, out):
    d = out / "instances/H"
    if system == "fakedisk":
        return json.loads((d / "store/log.json").read_text())
    return json.loads((d / "snapshot/state.json").read_text())


def test_checkpoints_are_the_session_ends_on_finals_clock():
    rows, asks = history()
    turns, ends = L.exchanges("H", rows)
    assert ends == {3, 6, 9} == {s["last_turn"] for s in table("H", rows)["sessions"]}
    assert [m["role"] for m in turns[0][2]] == ["user", "assistant"]
    with pytest.raises(SystemExit):
        L.by_checkpoint([dict(id="x", checkpoint_turn=4, question="?", kind="question")], ends)


@pytest.mark.parametrize("system", ["fakedisk", "fakemem"])
def test_a_question_at_checkpoint_t_sees_exchanges_one_to_t_only(tmp_path, fakes, system):
    rows, asks = history()
    run(system, tmp_path, rows, asks)
    got = hits(tmp_path)
    for a in asks:
        t = a["checkpoint_turn"]
        assert got[a["id"]] == [f"turn-{i}" for i in range(1, t + 1)], a["id"]
    done = json.loads((tmp_path / "instances/H/done.json").read_text())
    assert done["skipped"] == 0 and done["questions"] == 4 and done["window"] == L.WINDOW


@pytest.mark.parametrize("system", ["fakedisk", "fakemem"])
@pytest.mark.parametrize("crash_at", ["turn-2", "turn-4", "turn-5", "turn-7", "turn-9"])
def test_a_stop_anywhere_resumes_with_each_exchange_once_and_the_same_hits(tmp_path, fakes, system, crash_at):
    rows, asks = history()
    run(system, tmp_path / "clean", rows, asks)
    FAIL[crash_at] = "stop"
    with pytest.raises(Stop):
        run(system, tmp_path / "crashed", rows, asks)
    run(system, tmp_path / "crashed", rows, asks)
    assert held(system, tmp_path / "crashed") == [f"turn-{i}" for i in range(1, 10)]
    assert hits(tmp_path / "crashed") == hits(tmp_path / "clean")


def test_a_stop_mid_snapshot_swap_resumes_from_the_newest_complete_copy(tmp_path, fakes):
    rows, asks = history()
    run("fakedisk", tmp_path, rows, asks)
    d = tmp_path / "instances/H"
    (d / "done.json").unlink()
    snap = d / "snapshot"
    snap.replace(d / "snapshot.tmp")             # stopped after snapshot -> .old, before .tmp -> snapshot
    assert L.Store("fakedisk", d).latest() == d / "snapshot.tmp"
    for name, turn in (("snapshot.old", 6),):     # an older complete copy beside it loses
        B.write_json(d / name / L.MARK, dict(turn=turn))
    assert L.Store("fakedisk", d).latest() == d / "snapshot.tmp"
    (d / "snapshot.tmp" / L.MARK).unlink()        # an unmarked copy is incomplete: never chosen
    assert L.Store("fakedisk", d).latest() == d / "snapshot.old"


def test_a_rejected_exchange_is_recorded_and_ingestion_goes_on(tmp_path, fakes):
    rows, asks = history()
    FAIL["turn-5"] = "bad"
    run("fakedisk", tmp_path, rows, asks)
    d = tmp_path / "instances/H"
    assert [json.loads(x)["turn"] for x in (d / "skipped.jsonl").read_text().splitlines()] == [5]
    assert json.loads((d / "done.json").read_text())["skipped"] == 1
    assert "turn-5" not in hits(tmp_path)["f9@9#0"] and "turn-6" in hits(tmp_path)["f9@9#0"]


def test_skips_in_a_row_or_ollama_down_stop_the_stage_instead_of_skipping(tmp_path, fakes, monkeypatch):
    rows, asks = history()
    for t in range(2, 2 + L.SKIP_RUN):
        FAIL[f"turn-{t}"] = "bad"
    with pytest.raises(RuntimeError, match="in a row"):
        run("fakedisk", tmp_path / "a", rows, asks)
    FAIL.clear()
    FAIL["turn-2"] = "bad"
    monkeypatch.setattr(L, "ollama_up", lambda: False)
    with pytest.raises(RuntimeError, match="Ollama is down"):
        run("fakedisk", tmp_path / "b", rows, asks)
    assert not (tmp_path / "b/instances/H/skipped.jsonl").exists()


def test_wrap_finds_ices_units_by_the_read_passes_own_names(tmp_path, fakes):
    rows, asks = history()
    run("fakedisk", tmp_path / "search", rows, asks)
    ice = tmp_path / "ice"
    for a in asks:                               # written by the producer's own writer (TRAPS 157)
        R.write_unit(R.unit_path(ice, "recent_only", a["id"]),
                     dict(ask=a, checkpoint=a["checkpoint_turn"], question_time="t",
                          stage=dict(prompt_messages=[dict(role="system", content="S"),
                                                      dict(role="user", content=a["question"])])))
    B.wrap("fakedisk", "H", asks, tmp_path / "search", ice, tmp_path / "out")
    units = list((tmp_path / "out/units/fakedisk").glob("*.json"))
    assert len(units) == len(asks)
    unit = json.loads((tmp_path / "out/units/fakedisk" / "f6@6#0.json").read_text())
    assert unit["stage"]["memories"] == [f"turn-{i}" for i in range(1, 7)] and unit["checkpoint"] == 6


def test_the_plugs_are_lsreps_views_one_person_and_an_assistant():
    msgs = [dict(role="user", content="hi"), dict(role="assistant", content="hello")]
    assert [m["content"] for m in L.labelled(msgs)] == ["user: hi", "assistant: hello"]
    assert set(L.SYSTEMS) >= {"graphiti", "mem0", "amem"} and L.IN_MEMORY == {"amem"}


# ── the runner (experiments/z4/run_z4.py) ────────────────────────────────────────────────────────

def runner():
    spec = importlib.util.spec_from_file_location("run_z4", "experiments/z4/run_z4.py")
    Z4 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(Z4)
    return Z4


def test_the_runner_and_the_loop_agree_on_model_and_window():
    Z4 = runner()
    assert (Z4.Z4_MODEL, Z4.WINDOW) == (L.Z4_MODEL, L.WINDOW) and Z4.BASE_MODEL == B.LLM_MODEL


def test_one_system_through_every_history_shortest_first_and_grading_waits_until_checked():
    Z4 = runner()
    stages = Z4.z4_stages()
    searches = [s for s in stages if s.key.startswith("local-z4-search-") and s.history in Z4.HISTORY_ORDER]
    assert [s.system for s in searches] == [s for s in Z4.SYSTEMS for _ in Z4.HISTORY_ORDER]
    # revision 38: the six people come after FINAL's histories, each kept at every session end
    real = [s for s in stages if s.key.startswith("local-z4-search-") and s.history in Z4.F.REAL]
    assert len(real) == len(Z4.SYSTEMS) * len(Z4.F.REAL) and stages.index(searches[-1]) < stages.index(real[0])
    turns = [Z4.HISTORIES[h].turns for h in Z4.HISTORY_ORDER]
    assert turns == sorted(turns) and set(Z4.HISTORY_ORDER) == set(Z4.F.PRIVATE) | set(Z4.SYNTHETIC)
    assert all(s.SCRIPT == "lsrep.py" for s in stages if isinstance(s, (Z4.Z4Search, Z4.Z4Wrap)))
    # the six people's grades also wait for FINAL's six-people answers (test_the_six_peoples_z4_grades_...)
    grades = [s for s in stages if s.key.startswith("grade-z4-") and s.key.rsplit("-", 1)[1] not in Z4.F.REAL]
    assert grades and Z4.GRADE_CHECKED and not any(g.missing(None) for g in grades)   # checked on the slice
    # a slice is the trial the gate waits for: its grades run
    sliced = [s for s in Z4.z4_stages(limit=50) if s.key.startswith("grade-z4-") and s.key.rsplit("-", 1)[1] not in Z4.F.REAL]
    assert sliced and not any(g.missing(None) for g in sliced)


def test_cuts_are_counted_from_ollamas_own_log_lines(tmp_path):
    Z4 = runner()
    log = tmp_path / "x.ollama.log"
    log.write_text("slot      release: id  1 | task 7 | stop processing: n_tokens = 2498, truncated = 0\n"
                   "slot      release: id  0 | task 8 | stop processing: n_tokens = 131072, truncated = 1\n"
                   "something else entirely\n")
    assert Z4.count_cuts(log, tmp_path / "x.cuts.json") == 1
    assert json.loads((tmp_path / "x.cuts.json").read_text()) == dict(requests=2, cut=1, log="x.ollama.log")


def test_a_wrap_waits_for_finals_read_and_a_slice_keeps_its_asks(tmp_path, monkeypatch):
    Z4 = runner()
    monkeypatch.setattr(Z4, "FINAL_RUN", tmp_path)
    wrap = Z4.Z4Wrap("mem0", "S3", limit=50)
    assert wrap.missing(None)
    (tmp_path / "local-read-S3/units/recent_only").mkdir(parents=True)
    assert not wrap.missing(None)
    assert "--limit" in wrap.args(type("Ctx", (), dict(dir=tmp_path))())
    search = Z4.Z4Search("mem0", "S3", limit=50)
    assert search.exchanges() == 50



# ── source turns: each piece carries the exchanges its system records, through to LSREP's grader ──

def test_each_hit_saves_its_pieces_source_turns_beside_their_text(tmp_path, fakes):
    rows, asks = history()
    run("fakedisk", tmp_path, rows, asks)
    hit = json.loads((tmp_path / "instances/H/hits/f6@6#0.json").read_text())
    assert hit["memories"] == [f"turn-{i}" for i in range(1, 7)] and hit["sources"] == [[i] for i in range(1, 7)]


def wrapped(tmp_path, rows, asks):
    run("fakedisk", tmp_path / "search", rows, asks)
    ice = tmp_path / "ice"
    for a in asks:
        R.write_unit(R.unit_path(ice, "recent_only", a["id"]),
                     dict(ask=a, checkpoint=a["checkpoint_turn"], question_time="t",
                          stage=dict(prompt_messages=[dict(role="system", content="S"), dict(role="user", content=a["question"])])))
    L.wrap("fakedisk", "H", asks, tmp_path / "search", ice, tmp_path / "out")
    return {p.stem: json.loads(p.read_text()) for p in (tmp_path / "out/units/fakedisk").glob("*.json")}


def test_lsreps_wrap_lists_every_piece_with_its_turns_for_the_grader(tmp_path, fakes):
    rows, asks = history()
    unit = wrapped(tmp_path, rows, asks)["f3@3#0"]
    assert [(p["text"], p["source_turns"], p["type"]) for p in unit["stage"]["selected"]] == \
        [(f"turn-{i}", [i], "fakedisk") for i in (1, 2, 3)]
    assert unit["stage"]["memories"] == ["turn-1", "turn-2", "turn-3"]          # the prompt is unchanged


def test_lsreps_grader_judges_a_systems_pieces_that_cite_the_answer_turn(tmp_path, fakes, monkeypatch):
    from experiments.z2 import grade as G
    rows, asks = history()
    unit = wrapped(tmp_path, rows, asks)["f6@6#0"]
    unit["condition"] = "mem0"                                   # a system LSREP's grader now judges
    occ = dict(reference=dict(citations=[dict(turn=5)], required=["the answer"]))
    sent = []

    def judge(system, body):
        sent.append(json.loads(body))
        return dict(carried={"0": ["F1"]}, wrong=[])
    result, pending = G.semantic_credit([(unit, "an answer", occ)], judge, tmp_path)
    assert pending == 0 and [f["text"] for f in sent[0]["FRAGMENTS"]] == ["turn-5"]   # only the piece citing turn 5
    r = result["mem0|f6@6#0"]
    assert r["fragments_total"] == 6 and r["fragments_carrying"] == 1 and r["items_carried"] == 1
    for system in ("graphiti", "mem0", "amem"):
        assert system in G.SEMANTIC_CONDITIONS


def test_z4s_local_and_cloud_parts_split_every_stage_once():
    # FINAL revision 15: Z4's local part may run beside LongMemEval; its cloud part is tier 3
    from experiments.z4 import part as P
    from experiments.z4 import run_z4 as R
    every = [s.key for s in R.z4_stages()]
    local, cloud = P.keys("local"), P.keys("cloud")
    assert sorted(local + cloud) == sorted(every) and not set(local) & set(cloud)
    assert all(k.startswith(("cloud-answers-z4-", "grade-z4-", "cloud-answers-z44p-", "grade-z44p-")) for k in cloud)
    assert any(k.startswith("local-z4-verify-") for k in local) and any(k.startswith("local-z4-search4p-") for k in local)
    assert "prep-z4-model" in local and any(k.startswith("local-z4-search-") for k in local)


def test_a_memory_systems_controls_are_compared_with_finals_recent_only_replies(tmp_path, monkeypatch):
    # Z4: a system's folder holds only its own replies — without FINAL's recent-only control replies
    # the no-memory controls found nothing to compare and came out empty (found 2026-11-14)
    import json
    from types import SimpleNamespace as NS
    from experiments.z2 import answers as A
    from experiments.z2 import grade as G
    from experiments.z2 import read_passes as R

    def folder(root, cond, text):
        R.write_unit(R.unit_path(root / "read", cond, "c1"),
                     dict(condition=cond, ask=dict(id="c1", kind="control", question="hi"),
                          stage=dict(prompt_messages=[dict(role="user", content=f"{cond} prompt")])))
        A.run(root / "read", root / "ans", generate=lambda m, **_: NS(text=text, usage={}), meta={}, say=lambda *_: None)
        return root / "read", root / "ans"
    system = folder(tmp_path / "z4", "mem0", "memory reply")
    final = folder(tmp_path / "final", "recent_only", "plain reply")
    (tmp_path / "occ.json").write_text("[]")
    occ = tmp_path / "occ.json"
    # since e202ee4 the grader fills quotes from the history's own text; "X" has none (no question here needs it)
    import experiments.z2.ledger as L
    monkeypatch.setattr(L, "load_history", lambda history: [])
    contexts = G.load(*system, None, "X", occurrences=occ)
    base = G.baseline_controls(final, None, "X", occ)
    assert [c[0]["condition"] for c in base] == ["recent_only"]
    ask = lambda system_prompt, body: dict(better="A")
    alone, _ = G.controls(contexts, ask, tmp_path / "o1")
    paired, _ = G.controls(contexts + base, ask, tmp_path / "o2")
    assert alone == {} and set(paired) == {"mem0|c1"}
    assert G.planned_calls(contexts + base)["controls"] == 2 and G.planned_calls(contexts)["controls"] == 0


def test_z4_runs_graphiti_at_temperature_0_and_finals_locomo_setting_is_untouched(tmp_path, fakes, monkeypatch):
    # maintainer, 2026-11-14: Z4 decodes every system as ICE does (temperature 0); FINAL's LoCoMo
    # Graphiti ran at graphiti-core's default (1) and is kept as run — the module default stays None
    monkeypatch.setattr(B, "GRAPHITI_TEMPERATURE", None)
    assert L.TEMPERATURE == 0
    rows, asks = history()
    run("fakedisk", tmp_path, rows, asks)
    assert B.GRAPHITI_TEMPERATURE == 0
    import importlib.util
    fresh = importlib.util.spec_from_file_location("rb_fresh", BASE / "run_baseline.py")
    module = importlib.util.module_from_spec(fresh)
    fresh.loader.exec_module(module)
    assert module.GRAPHITI_TEMPERATURE is None


class FakeRepairing(FakeDisk):
    """An on-disk system that counts one repair per exchange, like Graphiti's wrapped_list."""

    def __init__(self, store):
        super().__init__(store)
        from types import SimpleNamespace
        self.g = SimpleNamespace(llm_client=SimpleNamespace(repairs={}))

    async def add(self, when, sid, msgs):
        await super().add(when, sid, msgs)
        r = self.g.llm_client.repairs
        r["NodeResolutions"] = r.get("NodeResolutions", 0) + 1

    def stats(self):
        return dict(repairs=dict(self.g.llm_client.repairs))


def test_repairs_counted_across_every_snapshot_reopen(tmp_path, fakes, monkeypatch):
    # 2026-11-22 slice: an on-disk store is reopened at each snapshot as a fresh object, and the
    # repairs before the last snapshot were lost (12 in the log, none in done.json)
    monkeypatch.setitem(L.SYSTEMS, "fakerepair", FakeRepairing)
    rows, asks = history()
    run("fakerepair", tmp_path, rows, asks)
    done = json.loads((tmp_path / "instances/H/done.json").read_text())
    assert done["stats"] == dict(repairs=dict(NodeResolutions=9))
    mark = json.loads((tmp_path / "instances/H/snapshot" / L.MARK).read_text())
    assert mark["stats"]["repairs"]["NodeResolutions"] == 9


def test_lanes_split_every_history_once_per_system_and_fill_only():
    Z4 = runner()
    for system in Z4.SYSTEMS:
        halves = [set(Z4.LANES[f"{system}_{s}"][1]) for s in "ab"]
        assert not halves[0] & halves[1] and halves[0] | halves[1] == set(Z4.HISTORY_ORDER)
    turns = [sum(Z4.HISTORIES[h].turns for h in half) for half in Z4.HALVES]
    assert abs(turns[0] - turns[1]) < 100
    every = {s.key for s in Z4.z4_stages()}
    keys = Z4.lane_keys("mem0_a")
    assert keys and set(keys) <= every and all("-mem0-" in k for k in keys)
    argv = Z4.with_lane_stages(["run_z4.py", "run", "--name", "main", "--lane", "mem0_a"])
    assert argv[-2:] == ["--only", ",".join(keys)]
    assert Z4.with_lane_stages(["x", "run", "--lane", "cloud", "--only", "a"]) == ["x", "run", "--lane", "cloud", "--only", "a"]


def hang(d, phase, key, times):
    d.mkdir(parents=True, exist_ok=True)
    with open(d / L.HUNG, "a") as f:
        for _ in range(times):
            f.write(json.dumps(dict(phase=phase, key=key, idle_minutes=20.0, at="t")) + "\n")


def test_an_exchange_that_hung_twice_is_skipped_once_is_tried_again(tmp_path, fakes):
    rows, asks = history()
    hang(tmp_path / "a/instances/H", "ingest", 5, L.HANG_TRIES)
    hang(tmp_path / "a/instances/H", "ingest", 7, L.HANG_TRIES - 1)
    run("fakedisk", tmp_path / "a", rows, asks)
    d = tmp_path / "a/instances/H"
    skipped = [json.loads(x) for x in (d / "skipped.jsonl").read_text().splitlines()]
    assert [s["turn"] for s in skipped] == [5] and skipped[0]["reason"].startswith("hung")
    assert held("fakedisk", tmp_path / "a") == [f"turn-{i}" for i in range(1, 10) if i != 5]
    done = json.loads((d / "done.json").read_text())
    assert done["skipped"] == 1 and done["hangs"] == 2 * L.HANG_TRIES - 1 and done["searches_hung"] == []


def test_a_search_that_hung_twice_is_saved_empty_and_marked(tmp_path, fakes):
    rows, asks = history()
    hang(tmp_path / "instances/H", "search", "f6@6#0", L.HANG_TRIES)
    run("fakedisk", tmp_path, rows, asks)
    hit = json.loads((tmp_path / "instances/H/hits/f6@6#0.json").read_text())
    assert hit["memories"] == [] and hit["sources"] == [] and hit["failed"].startswith("hung")
    assert hits(tmp_path)["ctl@6"] == [f"turn-{i}" for i in range(1, 7)]       # the other ask at 6 is searched
    assert json.loads((tmp_path / "instances/H/done.json").read_text())["searches_hung"] == ["f6@6#0"]


def test_a_saving_step_that_hung_twice_stops_the_stage(tmp_path, fakes):
    rows, asks = history()
    hang(tmp_path / "instances/H", "save", 6, L.HANG_TRIES)
    with pytest.raises(RuntimeError, match="saving the snapshot at 6"):
        run("fakedisk", tmp_path, rows, asks)


@pytest.mark.parametrize("system", ["fakedisk", "fakemem"])
def test_a_skip_after_the_snapshot_is_dropped_on_resume_so_nothing_counts_twice(tmp_path, fakes, system):
    rows, asks = history()
    FAIL["turn-5"] = "bad"
    FAIL["turn-6"] = "stop"                      # killed before the snapshot at 6: 4 and 5 are replayed
    with pytest.raises(Stop):
        run(system, tmp_path, rows, asks)
    FAIL.clear()                                 # on the rerun exchange 5 goes in
    run(system, tmp_path, rows, asks)
    assert held(system, tmp_path) == [f"turn-{i}" for i in range(1, 10)]
    assert json.loads((tmp_path / "instances/H/done.json").read_text())["skipped"] == 0


WORKER = '''
import json, sys, time
from pathlib import Path
d = Path(sys.argv[1]); runs = d / "runs"
n = int(runs.read_text()) + 1 if runs.exists() else 1
runs.write_text(str(n))
(d / "heartbeat.json").write_text(json.dumps(dict(phase="ingest", key=7, pid=0)))
if n <= int(sys.argv[2]):
    while True:                                  # spins at full CPU with no reply, as Kuzu did
        pass
print("worker done", flush=True)
'''


@pytest.mark.parametrize("hangs_before,code", [(0, 0), (1, 0), (3, 3)])
def test_the_supervisor_kills_a_spinning_worker_records_the_step_and_restarts(tmp_path, monkeypatch, hangs_before, code):
    import signal
    script = tmp_path / "worker.py"
    script.write_text(WORKER)
    monkeypatch.setattr(L, "__file__", str(script))
    monkeypatch.setattr(L, "STALL_MINUTES", 0.03)                     # ~2 s
    monkeypatch.setattr(L, "POLL_SECONDS", 0.2)
    before = signal.getsignal(signal.SIGTERM)
    try:
        got = L.supervise([str(tmp_path), str(hangs_before)], tmp_path)
    finally:
        signal.signal(signal.SIGTERM, before)
    hung = [json.loads(x) for x in (tmp_path / L.HUNG).read_text().splitlines()] if hangs_before else []
    assert got == code
    assert len(hung) == hangs_before and all((h["phase"], h["key"]) == ("ingest", 7) for h in hung)
    assert int((tmp_path / "runs").read_text()) == hangs_before + (code == 0)


CRASHER = '''
import json, os, sys
from pathlib import Path
d = Path(sys.argv[1]); runs = d / "runs"
n = int(runs.read_text()) + 1 if runs.exists() else 1
runs.write_text(str(n))
(d / "heartbeat.json").write_text(json.dumps(dict(phase="ingest", key=7, pid=0)))
if n <= int(sys.argv[2]):
    os.abort()                                   # dies by SIGABRT, as Kuzu did after `unordered_map::at`
print("worker done", flush=True)
'''


@pytest.mark.parametrize("crashes,code", [(0, 0), (1, 0), (2, 0), (3, 3)])
def test_the_supervisor_records_a_crashed_step_and_restarts_the_worker_itself(tmp_path, monkeypatch, crashes, code):
    """2026-12-12: a worker killed by a signal is restarted by the supervisor with its step recorded like a hang,
    never handed back to the runner unrecorded (which replayed the same exchange from the session end)."""
    import signal
    script = tmp_path / "worker.py"
    script.write_text(CRASHER)
    monkeypatch.setattr(L, "__file__", str(script))
    monkeypatch.setattr(L, "POLL_SECONDS", 0.05)
    before = signal.getsignal(signal.SIGTERM)
    try:
        got = L.supervise([str(tmp_path), str(crashes)], tmp_path)
    finally:
        signal.signal(signal.SIGTERM, before)
    rec = [json.loads(x) for x in (tmp_path / L.HUNG).read_text().splitlines()] if crashes else []
    assert got == code
    assert len(rec) == crashes and all((r["phase"], r["key"], r["crashed"]) == ("ingest", 7, -6) for r in rec)
    assert int((tmp_path / "runs").read_text()) == crashes + (code == 0)


def test_a_worker_that_fails_loudly_is_not_counted_as_a_crash(tmp_path, monkeypatch):
    import signal
    script = tmp_path / "worker.py"
    script.write_text("import sys; sys.exit(1)\n")
    monkeypatch.setattr(L, "__file__", str(script))
    monkeypatch.setattr(L, "POLL_SECONDS", 0.05)
    before = signal.getsignal(signal.SIGTERM)
    try:
        assert L.supervise([str(tmp_path)], tmp_path) == 1
    finally:
        signal.signal(signal.SIGTERM, before)
    assert not (tmp_path / L.HUNG).exists()


def test_an_exchange_that_crashed_twice_is_skipped_with_the_reason(tmp_path, fakes):
    rows, asks = history()
    d = tmp_path / "instances/H"
    d.mkdir(parents=True)
    (d / L.HUNG).write_text("".join(json.dumps(dict(phase="ingest", key=5, crashed=-6, at="t")) + "\n"
                                    for _ in range(L.HANG_TRIES)))
    run("fakedisk", tmp_path, rows, asks)
    skipped = [json.loads(x) for x in (d / "skipped.jsonl").read_text().splitlines()]
    assert [s["turn"] for s in skipped] == [5] and "crashed" in skipped[0]["reason"]
    assert held("fakedisk", tmp_path) == [f"turn-{i}" for i in range(1, 10) if i != 5]
    assert json.loads((d / "done.json").read_text())["crashes"] == L.HANG_TRIES


class Counting(FakeDisk):
    """FakeDisk that also counts every add it was asked for, across restarts."""
    calls = []

    async def add(self, when, sid, msgs):
        Counting.calls.append(sid)
        await super().add(when, sid, msgs)


@pytest.mark.parametrize("every", [False, True])
def test_saving_after_every_exchange_rewinds_a_crash_one_exchange_and_keeps_copies_at_session_ends(
        tmp_path, fakes, monkeypatch, every):
    monkeypatch.setitem(L.SYSTEMS, "counting", Counting)
    monkeypatch.setattr(L, "EVERY_EXCHANGE", {"counting"} if every else set())
    monkeypatch.setattr(L, "KEEP_CHECKPOINTS", True)
    Counting.calls = []
    rows, asks = history()
    FAIL["turn-5"] = "stop"                      # killed while adding 5 (session 4-6)
    with pytest.raises(Stop):
        asyncio.run(L.search("counting", "H", rows, asks, tmp_path, check_model=False))
    asyncio.run(L.search("counting", "H", rows, asks, tmp_path, check_model=False))
    d = tmp_path / "instances/H"
    assert json.loads((d / "store/log.json").read_text()) == [f"turn-{i}" for i in range(1, 10)]   # each once
    replayed = Counting.calls.count("turn-4")    # 4 was in the store before the crash
    assert replayed == (1 if every else 2)       # every exchange saved: 4 is never redone
    assert sorted(p.name for p in (d / "checkpoints").iterdir()) == ["cp-3", "cp-6", "cp-9"]
    assert hits(tmp_path) == {"ctl@6": [f"turn-{i}" for i in range(1, 7)], "f3@3#0": ["turn-1", "turn-2", "turn-3"],
                              "f6@6#0": [f"turn-{i}" for i in range(1, 7)], "f9@9#0": [f"turn-{i}" for i in range(1, 10)]}


def test_the_six_peoples_z4_grades_compare_controls_with_finals_six_people_answers(tmp_path, monkeypatch):
    """2026-12-12: the six's FINAL answers live in cloud-answers-real-<k> (there is no cloud-answers-<k>); a Z4 grade
    on one of the six points there, and waits until those answers are finished. The 14 old histories are unchanged."""
    from experiments.z4 import run_z4 as R
    monkeypatch.setattr(R, "FINAL_RUN", tmp_path)
    stages = {s.key: s for s in R.z4_stages()}
    ctx = type("C", (), dict(dir=tmp_path))()
    six, old = stages["grade-z4-mem0-STORY"], stages["grade-z44p-mem0-B"]
    args = six.cmd_args(ctx, tmp_path / "out")
    assert args[args.index("--baseline-units") + 1].endswith("local-read-real-STORY")
    assert args[args.index("--baseline-answers") + 1].endswith("cloud-answers-real-STORY")
    assert any("cloud-answers-real-STORY" in m for m in six.missing(ctx))          # not answered yet: waits
    (tmp_path / "cloud-answers-real-STORY").mkdir()
    (tmp_path / "cloud-answers-real-STORY/status.json").write_text('{"finished": false}')
    assert six.missing(ctx)
    (tmp_path / "cloud-answers-real-STORY/status.json").write_text('{"finished": true}')
    assert six.missing(ctx) == []
    old_args = old.cmd_args(ctx, tmp_path / "out")
    assert old_args[old_args.index("--baseline-answers") + 1].endswith("cloud-answers-B") and old.missing(ctx) == []
