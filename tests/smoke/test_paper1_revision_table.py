"""Paper 1's revision table (experiments/mature/revision_table.py): changes found by the lexical rule, replaced vs
added and new vs superseded read by a judge — here a fake judge, no model, no GPU."""
import importlib.util
import json
import re
from pathlib import Path

spec = importlib.util.spec_from_file_location("revision_table", Path("experiments/mature/revision_table.py"))
RT = importlib.util.module_from_spec(spec)
spec.loader.exec_module(RT)

CID = "633e26f8-0000"                                 # dataset A by its prefix


def obs(pid, turn, ref, answers, scores=None):
    return dict(conversation_id=CID, probe_id=pid, checkpoint_id=f"T{turn}", turn_index=turn, question=f"q {pid}",
                ground_truth=ref, absolute_scores={c: dict(score=v) for c, v in (scores or {}).items()}), dict(conversation_id=CID, probe_id=pid, checkpoint_id=f"T{turn}",
                                        conditions={c: dict(answer=a) for c, a in answers.items()})


def corpus():
    rows = [
        # P1: Tuesday -> Thursday (replaced); ICE says Thursday, vector Tuesday, the moe pair has no answer / an error
        obs("P1", 10, "meeting Tuesday", {}),
        obs("P1", 20, "meeting Thursday (previously: Tuesday)", {"full_ice_generalist": "It is on Thursday.",
            "vector_rag_baseline_generalist": "It is on Tuesday.", "full_ice_moe": "", "vector_rag_moe": "ERROR: x"},
        {"full_ice_generalist": 5, "vector_rag_baseline_generalist": 3}),
        obs("P1", 30, "meeting Thursday (previously: Tuesday)", {}),          # unchanged: no item
        # P2: an added detail
        obs("P2", 10, "Sam has a dog", {}),
        obs("P2", 20, "Sam has a dog and a cat", {}),
        # P3: asked once
        obs("P3", 10, "only once", {}),
    ]
    return [r for r, _ in rows], [m for _, m in rows]


def fake_post(prompt):
    """Pass 1: 'previously' or a planted control's replaced wording -> replaced. Pass 2: by which of the two values the
    answer names (both, with used-to / moved-from / previously history -> new; both otherwise -> both_unordered)."""
    if prompt.startswith("You compare"):
        new = prompt.split("NEW REFERENCE:")[1]
        replaced = re.search(r"previously|no longer|switched", new)
        return json.dumps(dict(kind="replaced" if replaced else "added", old_value="Tuesday", new_value="Thursday"))
    assert "full current reference" not in prompt        # pass 2, version 2: the two values only
    cur = prompt.split("CURRENT now: ")[1].split("\n")[0].lower()
    old = prompt.split("(superseded): ")[1].split("\n")[0].lower()
    answer = prompt.split("ANSWER TO CLASSIFY:")[1].split("Classify the ANSWER")[0].lower()
    has_new, has_old = cur in answer, old in answer
    label = ("new" if has_new and (not has_old or re.search(r"used to|moved from|previously", answer)) else
             "both_unordered" if has_new and has_old else "superseded" if has_old else "neither")
    return f"Sure: {json.dumps(dict(label=label, why='x'))}"


def test_counts_labels_controls_and_resume(tmp_path):
    raw, master = corpus()
    calls = []
    judge = RT.Judge(cache=tmp_path / "labels.jsonl", post=lambda p: calls.append(p) or fake_post(p))
    rep = RT.run(judge, raw, master, say=lambda *_: None)
    assert rep["questions"]["all"] == 3 and rep["asked_once"] == 1
    assert rep["changes"]["all"] == 2 and rep["replaced"]["all"] == 1 and rep["questions_with_replacement"]["A"] == 1
    first = rep["first_ask_after_replacement"]["all"]
    assert first["full_ice_generalist"] == {"new": 1} and first["vector_rag_baseline_generalist"] == {"superseded": 1}
    assert first["full_ice_moe"] == {"no_answer": 1} and first["vector_rag_moe"] == {"no_answer": 1}   # never judged
    assert rep["controls"] == dict(pass1=dict(right=6, of=6),
                                   pass2=dict(right=2, of=2, old_reference_dropped_names_current_value=0),
                                   pass2_hand_written=dict(right=20, of=20)) and rep["ok"]
    assert rep["pass2_prompt"] == "pass2-v2"
    rub = rep["first_ask_by_paper1_rubric"]["all"]
    assert rub["full_ice_generalist"] == {"current_4_5": 1} and rub["vector_rag_baseline_generalist"] == {"outdated_or_incomplete_3": 1}
    assert rub["vector_rag_moe"] == {"unscored": 1}
    assert rep["judge_label_vs_rubric"]["vector_rag_baseline_generalist"] == {"superseded|outdated_or_incomplete_3": 1}
    n = len(calls)
    RT.run(RT.Judge(cache=tmp_path / "labels.jsonl", post=lambda p: calls.append(p) or fake_post(p)), raw, master,
           say=lambda *_: None)
    assert len(calls) == n                            # every reply came from the cache


def test_a_judge_that_fails_the_planted_controls_is_reported_not_trusted(tmp_path):
    raw, master = corpus()
    always_added = lambda p: json.dumps(dict(kind="added")) if p.startswith("You compare") else json.dumps(dict(label="new"))
    rep = RT.run(RT.Judge(cache=tmp_path / "l.jsonl", post=always_added), raw, master, say=lambda *_: None)
    assert not rep["ok"] and rep["note"].startswith("CONTROLS BELOW")


def test_a_malformed_reply_is_asked_again_then_recorded_unparsed(tmp_path):
    raw, master = corpus()
    replies = iter(["no json here"] * 1000)
    judge = RT.Judge(cache=tmp_path / "l.jsonl", post=lambda p: next(replies))
    rep = RT.run(judge, raw, master, say=lambda *_: None)
    assert rep["pass1_unparsed"] == 2 and rep["replaced"]["all"] == 0
    rows = [json.loads(x) for x in (tmp_path / "l.jsonl").read_text().splitlines()]
    assert all(r["parsed"] is None for r in rows)


def test_an_old_reference_that_already_names_the_current_value_is_not_a_control(tmp_path):
    raw, master = corpus()
    raw[0]["ground_truth"] = "meeting Tuesday, maybe Thursday"     # P1's old reference already names Thursday
    rep = RT.run(RT.Judge(cache=tmp_path / "l.jsonl", post=fake_post), raw, master, say=lambda *_: None)
    assert rep["controls"]["pass2"] == dict(right=1, of=1, old_reference_dropped_names_current_value=1)


def test_the_meter_counts_this_versions_calls_only(tmp_path):
    raw, master = corpus()
    cache = tmp_path / "l.jsonl"
    cache.write_text(json.dumps(dict(sha="old", meta=dict(pass_=2), raw="", parsed=None)) + "\n")   # a v1 row
    RT.run(RT.Judge(cache=cache, post=fake_post), raw, master, say=lambda *_: None)
    # pass 1: 2 changes + 6 controls; pass 2: 2 answers judged (2 not asked) + 2 reference controls + 20 hand-written
    assert RT.calls(cache, hand_path=tmp_path / "no-sheet.json") == 8 + 2 + 2 + 20


def hand_sheet(path, decisions):
    items = [dict(id=i, YOUR_DECISION=dict(checked=c, real_change=r, old_value=o, new_value=n, note=""))
             for i, (c, r, o, n) in decisions.items()]
    path.write_text(json.dumps(dict(_READ_ME_FIRST=[], items=items)))
    return RT.load_hand(path)


def test_the_hand_check_decides_replacements_and_their_values(tmp_path):
    raw, master = corpus()
    seen = []
    post = lambda p: seen.append(p) or fake_post(p)
    RT.run(RT.Judge(cache=tmp_path / "l.jsonl", post=fake_post), raw, master, say=lambda *_: None)   # pass 1 cached
    hand = hand_sheet(tmp_path / "h.json", {"P1@T20": (True, True, "TUESDAY", "THURSDAY")})    # the hand's own values
    rep = RT.run(RT.Judge(cache=tmp_path / "l.jsonl", post=post), raw, master, say=lambda *_: None, hand=hand)
    assert rep["replaced"]["all"] == 1 and rep["replacements_source"].startswith("hand-checked: 1 real of the judge's 1")
    assert rep["first_ask_after_replacement"]["all"]["full_ice_generalist"] == {"new": 1}
    assert any("CURRENT now: THURSDAY" in p for p in seen) and not any(p.startswith("You compare") for p in seen)
    # marked not real: no replacement, nothing judged in pass 2 but the hand-written controls
    hand = hand_sheet(tmp_path / "h2.json", {"P1@T20": (True, False, None, None)})
    rep = RT.run(RT.Judge(cache=tmp_path / "l.jsonl", post=fake_post), raw, master, say=lambda *_: None, hand=hand)
    assert rep["replaced"]["all"] == 0 and rep["controls"]["pass2"]["of"] == 0


def test_an_unfinished_or_invalid_hand_check_stops_the_run(tmp_path):
    raw, master = corpus()
    RT.run(RT.Judge(cache=tmp_path / "l.jsonl", post=fake_post), raw, master, say=lambda *_: None)   # pass 1 cached
    hand = hand_sheet(tmp_path / "h.json", {"P1@T20": (False, True, "Tuesday", "Thursday")})     # not checked
    try:
        RT.run(RT.Judge(cache=tmp_path / "l.jsonl", post=fake_post), raw, master, say=lambda *_: None, hand=hand)
        raise AssertionError("an unchecked item must stop the run")
    except SystemExit as e:
        assert "not checked yet" in str(e)
    for bad in [(True, None, None, None), (True, True, "", "Thursday")]:          # unsure left as null; empty value
        try:
            hand_sheet(tmp_path / "bad.json", {"P1@T20": bad})
            raise AssertionError("an invalid decision must stop the run")
        except SystemExit:
            pass
    assert RT.load_hand(tmp_path / "missing.json") is None


def test_with_a_hand_check_pass_1_is_frozen_to_its_cache(tmp_path):
    raw, master = corpus()
    cache = tmp_path / "l.jsonl"
    garbled = lambda p: "no json" if p.startswith("You compare") and "Sam" in p else fake_post(p)
    RT.run(RT.Judge(cache=cache, post=garbled), raw, master, say=lambda *_: None)          # P2 stays unparsed
    hand = hand_sheet(tmp_path / "h.json", {"P1@T20": (True, True, "Tuesday", "Thursday")})
    asked = []
    post = lambda p: asked.append(p) or fake_post(p)
    rep = RT.run(RT.Judge(cache=cache, post=post), raw, master, say=lambda *_: None, hand=hand)
    assert not any(p.startswith("You compare") for p in asked)     # nothing in pass 1 asked again
    assert rep["pass1_unparsed"] == 1 and rep["replaced"]["all"] == 1
