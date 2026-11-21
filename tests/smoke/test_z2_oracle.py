"""Z2 S12 LongMemEval oracle adapter: pinned data, sessions sorted into separate
conversations, evidence turns tracked, question after the history, upstream yes/no."""

from datetime import datetime, timezone

import pytest

from experiments.z2 import oracle as O


def test_pinned_file_loads_all_500():
    data = O.load_instances()
    assert len(data) == 500 and sum(i["question_id"].endswith("_abs") for i in data) == 30


def test_refuses_a_file_that_differs_from_its_hash(tmp_path):
    bad = tmp_path / "oracle"
    bad.write_text("[]")
    with pytest.raises(ValueError, match="pinned"):
        O.load_instances(bad)


def test_layout_sorts_sessions_and_keeps_every_turn():
    inst = dict(question_id="q1", question="?", question_type="multi-session", answer="a",
                question_date="2023/06/01 (Thu) 10:00",
                haystack_session_ids=["late", "early"], haystack_dates=["2023/05/20 (Sat) 02:21", "2023/05/01 (Mon) 09:00"],
                haystack_sessions=[[dict(role="user", content="u2", has_answer=True), dict(role="assistant", content="a2")],
                                   [dict(role="user", content="u1"), dict(role="assistant", content="a1"),
                                    dict(role="user", content="dangling")]])
    plan = O.layout(inst)
    assert [s["session_id"] for s in plan["sessions"]] == ["early", "late"]
    early, late = plan["conversations"]["lme00"], plan["conversations"]["lme01"]
    assert [r["prompt"] for r in early] == ["u1", "dangling"] and early[1]["response"] == ""
    assert early[0]["timestamp"] == datetime(2023, 5, 1, 9, tzinfo=timezone.utc)
    assert plan["evidence"] == [dict(slug="lme01", turn=1, session_id="late")]
    assert plan["eligible"] and plan["question_time"] > late[-1]["timestamp"]


def test_an_empty_session_is_left_out_and_counted():
    # LongMemEval-S ships sessions with no messages; an empty conversation crashed the replay
    inst = dict(question_id="q1", question="?", question_type="multi-session", answer="a",
                question_date="2023/06/01 (Thu) 10:00", haystack_session_ids=["blank", "real"],
                haystack_dates=["2023/05/01 (Mon) 09:00", "2023/05/02 (Tue) 09:00"],
                haystack_sessions=[[], [dict(role="user", content="u1"), dict(role="assistant", content="a1")]])
    plan = O.layout(inst)
    assert list(plan["conversations"]) == ["lme00"] and plan["conversations"]["lme00"][0]["prompt"] == "u1"
    assert [s["session_id"] for s in plan["sessions"]] == ["real"] and plan["empty_sessions"] == ["blank"]


def test_upstream_verdict_parses_the_first_yes_or_no():
    assert O._yes("Yes.") is True and O._yes("no, it misses the date") is False
    assert O._yes("The response is correct: yes") is True and O._yes("unclear") is None


def test_longmemeval_s_slice_loads_and_keeps_only_evidence_sessions_for_the_control():
    import json
    O.select_dataset("s")
    try:
        data = {i["question_id"]: i for i in O.load_instances()}
        ids = json.loads((O.ROOT / "experiments/lme/final_slice.json").read_text())["question_ids"]
        inst = data[ids[0]]
        plan = O.layout(inst)
        flagged = [s for s in plan["sessions"] if s["evidence"]]
        assert flagged and len(flagged) == len(set(inst["answer_session_ids"]) & set(inst["haystack_session_ids"]))
        assert len(flagged) < len(plan["sessions"])
    finally:
        O.select_dataset("oracle")


def test_grade_oracle_grades_answers_side_by_side(tmp_path, monkeypatch):
    """S12 grading: LongMemEval's own yes/no and the Muse grade per answer, incomplete ones ungraded
    (answers 4 at a time since 2026-10-28; S12's ~2,500 grades one at a time were ~10 hours)."""
    import json
    from experiments.z2 import oracle as O
    from experiments.z2 import read_passes as R
    inst = dict(question_id="q1", haystack_sessions=[[dict(role="user", content="my dog is Rex", has_answer=True)]])
    monkeypatch.setattr(O, "load_instances", lambda: [inst])
    ask = dict(id="q1", type="single-session-user", question="dog?", answer="Rex", abstention=False)
    answers = tmp_path / "answers"
    answers.mkdir()
    rows = [dict(prompt_sha256="a", finish="complete", text="Rex"), dict(prompt_sha256="b", finish="incomplete", text="")]
    (answers / "answers.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (answers / "index.json").write_text(json.dumps(dict(index={"full|q1": "a", "bare_vector|q1": "b"})))
    for cond in ("full", "bare_vector"):
        R.write_unit(R.unit_path(tmp_path / "units", cond, "q1"), dict(condition=cond, ask=ask))
    results, pending = O.grade_oracle(tmp_path / "units", answers, tmp_path / "out",
                                      ask=lambda system, prompt: dict(grade="correct", score=5), ask_text=lambda prompt: "yes")
    assert results["full|q1"]["upstream"] is True and results["full|q1"]["grade"] == "correct" and not pending
    assert results["bare_vector|q1"]["status"] == "ungraded"

    def cut(prompt):                                    # a reply stopped by its output cap, every time
        from experiments.lme.cloud_provider import CloudCompletionError
        raise CloudCompletionError("cloud answer completion was not successful: incomplete")
    out = tmp_path / "out-cut"
    for attempt in range(3):                            # retried, then recorded unjudged; never a crash
        results, pending = O.grade_oracle(tmp_path / "units", answers, out, ask=None, ask_text=cut, upstream_only=True)
        assert pending == (1 if attempt < 2 else 0)
    assert results["full|q1"]["status"] == "unjudged" and "incomplete" in results["full|q1"]["reason"]
    assert json.loads((out / "status.json").read_text())["finished"] is True


def test_workers_split_the_questions_each_with_its_own_database():
    from experiments.z2 import oracle as O
    argv = ["experiments/z2/oracle.py", "run", "--database", "ice_z2_main_lme", "--out", "logs/x", "--workers", "2"]
    assert O.worker_argv(argv, 1, 2) == ["experiments/z2/oracle.py", "run", "--database", "ice_z2_main_lme_1",
                                         "--out", "logs/x", "--shard", "1/2"]


def test_a_stop_reaches_every_worker(tmp_path):
    """The runner stops the parent only; the workers ran on after it (2026-10-28)."""
    import signal, subprocess, sys, time
    script = tmp_path / "parent.py"
    script.write_text(
        "import signal, subprocess, sys\n"
        "kids = [subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)']) for _ in range(2)]\n"
        "def stop(n, f):\n    [k.send_signal(n) for k in kids if k.poll() is None]\n"
        "signal.signal(signal.SIGTERM, stop)\n"
        "print(' '.join(str(k.pid) for k in kids), flush=True)\n"
        "sys.exit(max(k.wait() for k in kids) and 0)\n")
    parent = subprocess.Popen([sys.executable, str(script)], stdout=subprocess.PIPE, text=True)
    pids = [int(x) for x in parent.stdout.readline().split()]
    parent.send_signal(signal.SIGTERM)
    parent.wait(timeout=10)
    time.sleep(0.3)
    import os
    alive = []
    for pid in pids:
        try:
            os.kill(pid, 0); alive.append(pid)
        except ProcessLookupError:
            pass
    assert not alive


def test_outputs_under_a_linked_logs_folder_are_accepted_and_others_refused(tmp_path, monkeypatch):
    # a worktree's logs/z2-run-main links into the main checkout's logs; ".." out of logs/ is still refused
    import sys
    target = tmp_path / "elsewhere"
    target.mkdir()
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs" / "linked").symlink_to(target)
    from scripts.z1 import private_logs
    monkeypatch.setattr(private_logs, "LOGS", tmp_path / "logs")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(O, "run", lambda *a, **k: [])
    monkeypatch.setenv("ICE_TEST_DATABASE", "ice_z2_x")
    monkeypatch.setattr(sys, "argv", ["oracle.py", "run", "--database", "ice_z2_x", "--out", "logs/linked/run"])
    assert O.main() == 0
    monkeypatch.setattr(sys, "argv", ["oracle.py", "run", "--database", "ice_z2_x", "--out", "logs/../src"])
    with pytest.raises(ValueError, match="private"):
        O.main()


# ── resume and the turn meter (2026-11-13: a stop restarted each unfinished question at turn 1) ──

def _one_turn_inst(qid):
    return dict(question_id=qid, question="?", question_type="multi-session", answer="a",
                question_date="2023/06/01 (Thu) 10:00", haystack_session_ids=["s1"],
                haystack_dates=["2023/05/01 (Mon) 09:00"],
                haystack_sessions=[[dict(role="user", content="u1"), dict(role="assistant", content="a1")]])


def _fake_run(tmp_path, monkeypatch, *, replay=None):
    """O.run with the database, replay and reads stubbed; returns the calls made."""
    import sqlalchemy
    from experiments.z2 import read_passes
    calls = []
    monkeypatch.setattr(O, "load_instances", lambda: [_one_turn_inst("q1")])
    monkeypatch.setattr(sqlalchemy, "create_engine", lambda url: "engine")
    monkeypatch.setattr(read_passes, "Reader", lambda: "reader")
    monkeypatch.setattr(O, "wipe", lambda engine: calls.append("wipe"))
    monkeypatch.setattr(O, "restore_final", lambda d: calls.append("restore_final"))
    monkeypatch.setattr(O, "read", lambda inst, plan, out, reader: {"turns": 1})

    def fake_replay(inst, plan, directory, resume=False):
        calls.append(("replay", resume))
        if replay:
            replay(directory, resume)
    monkeypatch.setattr(O, "replay", fake_replay)
    return calls


def _checkpointed(directory, trace, completed=None):
    import json
    (directory / "seed.recovery" / "generation-x").mkdir(parents=True)
    (directory / "seed.recovery" / "current.json").write_text('{"generation": "generation-x"}')
    (directory / "seed.recovery" / "generation-x" / "recovery.json").write_text(
        json.dumps({"state": {"completed": completed or {"lme00": 1}}}))
    (directory / "seed.jsonl").write_text(trace)


def test_an_unfinished_question_with_a_checkpoint_resumes_instead_of_restarting(tmp_path, monkeypatch, capsys):
    calls = _fake_run(tmp_path, monkeypatch)
    q = tmp_path / "instances" / "q1"
    # the trace ran 5 turns past nothing; the checkpoint holds 3 — the resume point is the checkpoint
    _checkpointed(q, '{"event": "written"}\n' * 5, completed={"lme00": 2, "lme01": 1})
    assert O.run(tmp_path) == []
    assert calls == [("replay", True)]                       # no wipe, the trace kept
    assert (q / "seed.jsonl").exists()
    done = __import__("json").loads((q / "done.json").read_text())
    assert done["resumed_after"] == 3 and "resuming q1 after turn 3" in capsys.readouterr().out


def test_a_stop_during_the_reads_restores_the_finished_store_first(tmp_path, monkeypatch):
    calls = _fake_run(tmp_path, monkeypatch)
    _checkpointed(tmp_path / "instances" / "q1", '{"event": "written"}\n{"event": "complete"}\n')
    O.run(tmp_path)
    assert calls == ["restore_final", ("replay", True)]


def test_a_refused_resume_says_so_and_replays_from_turn_one(tmp_path, monkeypatch, capsys):
    def refuse(directory, resume):
        if resume:
            raise ValueError("replay inputs changed; refusing resume")
    calls = _fake_run(tmp_path, monkeypatch, replay=refuse)
    _checkpointed(tmp_path / "instances" / "q1", '{"event": "written"}\n')
    assert O.run(tmp_path) == []
    assert calls == [("replay", True), "wipe", ("replay", False)]
    out = capsys.readouterr().out
    assert "WARNING: q1 resume stopped (replay inputs changed; refusing resume)" in out
    assert "a refused checkpoint or an error in the replay" in out


def test_an_error_that_recurs_from_turn_one_is_recorded_as_the_replays(tmp_path, monkeypatch):
    # 2026-11-21: a blank LongMemEval turn failed the fact writer on resume AND from turn 1,
    # ten times, each logged as "cannot resume"; the recorded reason now says it recurred
    def broken(directory, resume):
        raise ValueError("missing_source_windows")
    calls = _fake_run(tmp_path, monkeypatch, replay=broken)
    _checkpointed(tmp_path / "instances" / "q1", '{"event": "written"}\n')
    failures = O.run(tmp_path)
    assert calls == [("replay", True), "wipe", ("replay", False)]
    assert failures == [dict(question_id="q1", reason="RuntimeError: fails from turn 1 too: "
                                                      "ValueError: missing_source_windows")]
    assert not (tmp_path / "instances" / "q1" / "done.json").exists()


def test_an_attempt_without_a_checkpoint_starts_afresh(tmp_path, monkeypatch):
    calls = _fake_run(tmp_path, monkeypatch)
    q = tmp_path / "instances" / "q1"
    q.mkdir(parents=True)
    (q / "stale.txt").write_text("x")
    O.run(tmp_path)
    assert calls == ["wipe", ("replay", False)] and not (q / "stale.txt").exists()


def test_turn_progress_counts_turns_inside_unfinished_questions(tmp_path):
    import json
    (tmp_path / "turn_plan.json").write_text(json.dumps({"a": 200, "b": 250, "c": 300}))
    a, b = tmp_path / "instances" / "a", tmp_path / "instances" / "b"
    a.mkdir(parents=True), b.mkdir(parents=True)
    (a / "done.json").write_text(json.dumps(dict(turns=200, seconds=6000)))
    (b / "seed.jsonl").write_text('{"event": "turn"}\n{"event": "written"}\n' * 40)
    p = O.turn_progress(tmp_path)
    assert (p["turns"], p["total_turns"], p["questions"], p["total_questions"]) == (240, 750, 1, 3)
    assert p["seconds_per_turn"] == 30


def test_the_turn_plan_lists_only_replayable_questions(tmp_path, monkeypatch):
    import json
    late = dict(_one_turn_inst("late"), question_date="2023/04/01 (Sat) 10:00")   # before its history
    O.write_turn_plan(tmp_path, [_one_turn_inst("q1"), late])
    assert json.loads((tmp_path / "turn_plan.json").read_text()) == {"q1": 1}


# ── revision 14: a question asked on its history's last day (23 of FINAL's 100 were dropped) ──

def _same_day(question_date, sessions):
    return dict(question_id="q", question="?", question_type="temporal-reasoning", answer="a",
                question_date=question_date, haystack_session_ids=[f"s{k}" for k in range(len(sessions))],
                haystack_dates=[d for d, _ in sessions],
                haystack_sessions=[[m for t in range(n) for m in (dict(role="user", content=f"u{t}"),
                                                                    dict(role="assistant", content=f"a{t}"))]
                                   for _, n in sessions])


def test_a_question_minutes_after_its_last_session_starts_is_asked_after_the_history():
    plan = O.layout(_same_day("2023/05/30 (Tue) 17:09", [("2023/05/30 (Tue) 17:04", 6)]))
    end = plan["conversations"]["lme00"][-1]["timestamp"]
    assert plan["eligible"] and plan["question_time"] > end and plan["question_time"].date().isoformat() == "2023-05-30"
    assert plan["turn_gap_seconds"] == 120 and plan["question_time_moved_minutes"] == 7


def test_a_session_dated_after_the_question_on_the_same_day_is_replayed_before_it():
    plan = O.layout(_same_day("2023/05/29 (Mon) 08:51", [("2023/05/28 (Sun) 10:00", 2), ("2023/05/29 (Mon) 23:50", 3)]))
    assert plan["eligible"] and plan["question_time"] > plan["conversations"]["lme01"][-1]["timestamp"]


def test_spaced_turns_past_midnight_are_packed_so_the_question_keeps_its_date():
    plan = O.layout(_same_day("2023/03/08 (Wed) 23:58", [("2023/03/08 (Wed) 23:57", 6)]))
    assert plan["eligible"] and plan["question_time"].date().isoformat() == "2023-03-08"
    assert plan["turn_gap_seconds"] < 120


def test_a_history_reaching_a_later_day_than_the_question_stays_unreplayable():
    plan = O.layout(_same_day("2023/05/29 (Mon) 08:51", [("2023/05/30 (Tue) 09:00", 2)]))
    assert not plan["eligible"]


def test_a_question_already_after_its_history_is_untouched():
    plan = O.layout(_same_day("2023/06/01 (Thu) 10:00", [("2023/05/30 (Tue) 17:04", 6)]))
    assert plan["eligible"] and plan["question_time_moved_minutes"] is None and plan["turn_gap_seconds"] == 120


def _full_unit(tmp_path, ask_id, system):
    import json
    from experiments.z2 import read_passes as R
    unit = dict(policy="p", history="lme-oracle", condition="full", ask=dict(id=ask_id),
                stage=dict(prompt_messages=[dict(role="system", content=system), dict(role="user", content="q?")]))
    R.write_unit(R.unit_path(tmp_path / "local-lmes", "full", ask_id), unit)
    return unit


def test_relevance_units_append_the_sentence_and_change_nothing_else(tmp_path):
    import json
    from src.api.prompt_assembler import MEMORY_USE_RELEVANCE
    base = "Be specific. Answer ... response complete and well-grounded."
    _full_unit(tmp_path, "q1", base + "\n\n[memory block]")
    assert O.relevance_units(tmp_path / "local-lmes", tmp_path / "out") == 1
    [path] = (tmp_path / "out" / "units" / "instr_relevance").glob("*.json")
    unit = json.loads(path.read_text())
    full = json.loads(next((tmp_path / "local-lmes" / "units" / "full").glob("*.json")).read_text())
    assert unit["condition"] == "instr_relevance" and unit["derived"]["from_condition"] == "full"
    assert unit["stage"]["prompt_messages"][0]["content"] == \
        "Be specific. Answer ... response complete and well-grounded." + MEMORY_USE_RELEVANCE + "\n\n[memory block]"
    assert unit["stage"]["prompt_messages"][1:] == full["stage"]["prompt_messages"][1:]
    assert path.name == next((tmp_path / "local-lmes" / "units" / "full").glob("*.json")).name


def test_relevance_units_refuse_a_prompt_they_cannot_place_the_sentence_in(tmp_path):
    import pytest
    from src.api.prompt_assembler import MEMORY_USE_RELEVANCE
    _full_unit(tmp_path, "q1", "no anchor here")
    with pytest.raises(ValueError, match="not the base one"):
        O.relevance_units(tmp_path / "local-lmes", tmp_path / "out")
    _full_unit(tmp_path, "q1", "x response complete and well-grounded." + MEMORY_USE_RELEVANCE)
    with pytest.raises(ValueError, match="not the base one"):
        O.relevance_units(tmp_path / "local-lmes", tmp_path / "out2")
    with pytest.raises(ValueError, match="no full units"):
        O.relevance_units(tmp_path / "empty", tmp_path / "out3")


def test_the_exploratory_stages_sit_outside_finals_tiers():
    from experiments.final import cloud_tier as CT
    from experiments.final import run_final as F
    keys = [s.key for s in F.final_stages()]
    explore = ["explore-lmes-instr-units", "explore-lmes-instr-answers", "explore-lmes-instr-grade"]
    assert all(k in keys for k in explore) and all(CT.tier_of(k) is None for k in explore)
    assert keys.index("explore-lmes-instr-units") > keys.index("grade-lmes-special")
