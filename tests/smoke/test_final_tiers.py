"""Pre-registration revision 15: FINAL's cloud work runs in tiers — main results, then the long/full-context
special cases, then (after Z4) the second-model checks. The special answers go into the main stages'
folders later, and a second grading pass scores only them; each stage keeps its own finished mark."""

import json
from types import SimpleNamespace as NS

from experiments.final import cloud_tier as CT
from experiments.final import ready_answers as RA
from experiments.final import run_final as F
from experiments.z2 import answers as A
from experiments.z2 import read_passes as R


def units(root, rows):
    for cond, ask, text in rows:
        R.write_unit(R.unit_path(root, cond, ask), dict(condition=cond, ask=dict(id=ask, kind="question"),
                                                        stage=dict(prompt_messages=[dict(role="user", content=text)])))
    return root


def test_a_later_pass_by_condition_keeps_the_earlier_answers_in_the_index(tmp_path):
    src = units(tmp_path / "read", [("full_default", "a", "q1"), ("long_context", "a", "q1 long")])
    gen = lambda messages, **_: NS(text="ans", usage={})
    A.run(src, tmp_path / "ans", generate=gen, meta={}, say=lambda *_: None, conditions=["full_default"])
    A.run(src, tmp_path / "ans", generate=gen, meta={}, say=lambda *_: None, conditions=["long_context"])
    index = json.loads((tmp_path / "ans" / "index.json").read_text())["index"]
    assert set(index) == {"full_default|a", "long_context|a"}      # the rewrite used to drop full_default


def _answered(tmp_path):
    src = units(tmp_path / "read", [("full_default", "a", "q1"), ("long_context", "a", "q1 long")])
    A.run(src, tmp_path / "ans", generate=lambda m, **_: NS(text="ans", usage={}), meta={}, say=lambda *_: None)
    return src, tmp_path / "ans"


def test_the_beam_and_locomo_graders_leave_excluded_conditions_for_the_later_pass(tmp_path):
    from experiments.beam import grade as BG
    from experiments.locomo import grade as LG
    src, ans = _answered(tmp_path)
    for grader in (BG, LG):
        assert {u["condition"] for u, _ in grader.contexts(src, ans)} == {"full_default", "long_context"}
        assert {u["condition"] for u, _ in grader.contexts(src, ans, ("long_context",))} == {"full_default"}


def test_grade_py_leaves_excluded_conditions_for_the_later_pass(tmp_path, monkeypatch):
    from experiments.z2 import grade as G
    from experiments.z2 import ledger as L
    monkeypatch.setattr(L, "load_history", lambda history: [])     # 'X' is no history; no key here cites a turn
    src, ans = _answered(tmp_path)
    occ = tmp_path / "occ.json"
    occ.write_text("[]")
    every = G.load(src, ans, None, "X", occurrences=occ)
    main = G.load(src, ans, None, "X", occurrences=occ, exclude=("long_context",))
    assert {u["condition"] for u, _, _ in every} == {"full_default", "long_context"}
    assert {u["condition"] for u, _, _ in main} == {"full_default"}


def test_main_and_special_answer_stages_share_a_folder_and_keep_their_own_marks(tmp_path):
    main = F.tiered_answers("BEAM-100K-1", 60, F.BEAM_ANSWERED, tier="main")
    special = F.tiered_answers("BEAM-100K-1", 60, F.BEAM_ANSWERED, tier="special")
    assert (main.key, special.key) == ("cloud-answers-BEAM-100K-1", "cloud-answers-BEAM-100K-1-special")
    assert main.conditions == ("full_default", "bare_vector") and special.conditions == ("long_context",)
    ctx = NS(dir=tmp_path)
    assert main.out(ctx) == special.out(ctx)
    main.out(ctx).mkdir()
    (main.out(ctx) / "status.json").write_text(json.dumps(dict(finished=True)))     # answers.py's, last pass
    assert not main.complete(ctx) and not special.complete(ctx)
    main.mark(ctx).write_text(json.dumps(dict(finished=True)))
    assert main.complete(ctx) and not special.complete(ctx)


def test_a_later_grading_pass_counts_only_its_own_mark(tmp_path):
    main = F.beam_grade("BEAM-100K-1", exclude=F.SPECIAL)
    later = F.beam_grade("BEAM-100K-1", stage_key="grade-BEAM-100K-1-special")
    ctx = NS(dir=tmp_path)
    assert main.out(ctx) == later.out(ctx)
    main.out(ctx).mkdir()
    (main.out(ctx) / "status.json").write_text(json.dumps(dict(finished=True)))
    assert main.complete(ctx) and not later.complete(ctx)
    assert "--exclude-conditions" in main.cmd_args(ctx, main.out(ctx))
    assert "--exclude-conditions" not in later.cmd_args(ctx, later.out(ctx))


def test_the_cloud_order_is_main_then_special_then_second_model():
    keys = [s.key for s in F.final_stages() if CT.tier_of(s.key)]
    # revision 15's plan ends at the last second-model stage; the stages added after FINAL (grade-local-ice on
    # 2026-12-01 onward) are listed after it, each block with its own order, and are outside revision 15's tiers
    end = max(i for i, k in enumerate(keys) if CT.tier_of(k) == "second-model")
    plan = keys[:end + 1]
    order = [CT.TIERS.index(CT.tier_of(k)) for k in plan]
    assert order == sorted(order)                      # main answers, main grades, special, second model
    assert "cloud-answers-LOCOMO-special" in plan and "grade-lmes-special" in plan and "grade-B-special" in plan
    assert plan[-1].startswith("crossjudge-") and "subset" in plan
    assert keys[end + 1] == "grade-local-ice"          # the first stage after the plan: a new one starts no earlier


def stage(key, needs=(), done=False):
    return NS(key=key, needs=tuple(needs), complete=lambda ctx, d=done: d)


def test_revision_13s_answer_list_and_the_tiers_never_offer_a_special_stage_early():
    stages = [stage("local-read-B", done=True), stage("cloud-answers-B", ["local-read-B"]),
              stage("cloud-answers-B-special", ["local-read-B"]), stage("grade-B", ["cloud-answers-B"]),
              stage("grade-B-special", ["grade-B"]), stage("subset", ["grade-B"])]
    assert RA.ready(None, stages) == ["cloud-answers-B"]
    assert CT.ready(None, stages, "main-answers") == ["cloud-answers-B"]
    assert CT.ready(None, stages, "special") == ["cloud-answers-B-special"]
    assert CT.ready(None, stages, "second-model") == []


def test_the_longmemeval_grader_leaves_full_context_for_the_later_pass(tmp_path, monkeypatch):
    from experiments.z2 import oracle as O
    inst = dict(question_id="q1", haystack_sessions=[[dict(role="user", content="my dog is Rex", has_answer=True)]])
    monkeypatch.setattr(O, "load_instances", lambda: [inst])
    ask = dict(id="q1", type="single-session-user", question="dog?", answer="Rex", abstention=False)
    answers = tmp_path / "answers"
    answers.mkdir()
    rows = [dict(prompt_sha256="a", finish="complete", text="Rex"), dict(prompt_sha256="b", finish="complete", text="Rex")]
    (answers / "answers.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (answers / "index.json").write_text(json.dumps(dict(index={"full|q1": "a", "full_context|q1": "b"})))
    for cond in ("full", "full_context"):
        R.write_unit(R.unit_path(tmp_path / "units", cond, "q1"), dict(condition=cond, ask=ask))
    yes = lambda prompt: "yes"
    first, _ = O.grade_oracle(tmp_path / "units", answers, tmp_path / "out", ask=None, ask_text=yes,
                              upstream_only=True, exclude=("full_context",))
    assert set(first) == {"full|q1"}
    later, _ = O.grade_oracle(tmp_path / "units", answers, tmp_path / "out", ask=None, ask_text=yes, upstream_only=True)
    assert set(later) == {"full|q1", "full_context|q1"}


def test_a_tier_chains_a_need_listed_before_it_and_tiers_chain_in_order():
    # audit-B → grade-B in one run: the runner counts a need it finished earlier in the same run
    stages = [stage("cloud-answers-B", done=True), stage("audit-B"), stage("grade-B", ["cloud-answers-B", "audit-B"]),
              stage("grade-B-special", ["grade-B"]), stage("grade-L", ["cloud-answers-L"]),
              stage("cloud-answers-L")]
    assert CT.ready(None, stages, "main-grades") == ["audit-B", "grade-B"]
    assert CT.ready(None, stages, "special") == []                       # its main grade is not done
    assert CT.ready(None, stages, ["main-grades", "special"]) == ["audit-B", "grade-B", "grade-B-special"]


def test_a_grade_stage_plans_its_own_calls_and_a_later_pass_counts_only_its_share(tmp_path):
    ctx = NS(dir=tmp_path, need_status=lambda key: "done")
    args = lambda ctx, out: ["-c", "import sys, json; open(sys.argv[sys.argv.index('--plan-only') + 1], 'w')"
                                   ".write(json.dumps({'grade': 10, 'claims': 7}))"]
    first = F.FinalGrade("grade-X", "grade X", args, ())
    later = F.FinalGrade("grade-X-special", "grade X special", args, (), out_key="grade-X")
    assert first.total(ctx) == 17 and first.done(ctx) == 0           # planned before it starts
    (tmp_path / "grade-X" / "meter-plan-grade-X-special.json").write_text(json.dumps({"grade": 13, "claims": 9}))
    assert later.total(ctx) == 22 - 17 and later.done(ctx) == 0       # its own share, nothing done yet
    (tmp_path / "grade-X" / "grade-raw.jsonl").write_text('{"seconds": 8}\n' * 17)
    assert first.done(ctx) == 17 and later.done(ctx) == 0              # the first pass's rows are not its own
    assert first.rate(ctx) == 8 / F.FinalGrade.WORKERS                 # 8 s calls, WORKERS side by side


def test_a_later_pass_is_sized_against_the_first_pass_on_the_plans_own_terms(tmp_path):
    # 2026-11-17: the first pass's meter held its REAL claim count (2-2.5 per answer), the later
    # pass's plan an estimate (0.73 per answer); the difference went below zero and every special
    # stage read 0/1. The first pass's claims are now re-estimated at the plan's own share.
    ctx = NS(dir=tmp_path, need_status=lambda key: "done")
    later = F.FinalGrade("grade-X-special", "grade X special", None, (), out_key="grade-X")
    out = tmp_path / "grade-X"
    out.mkdir()
    (out / "meter.json").write_text(json.dumps({"grade": 16, "claims": 30, "claims_estimated": False, "controls": 4}))
    (out / "meter-plan-grade-X-special.json").write_text(json.dumps({"grade": 20, "claims": 10, "controls": 4}))
    assert later.total(ctx) == 6                                       # 4 more answers + their 2 claims
    (out / "meter.json").write_text(json.dumps({"grade": 16, "claims": 8, "claims_estimated": True, "controls": 4}))
    assert later.total(ctx) == 6                                       # an estimate is already on the same terms


def test_a_private_historys_grader_reads_the_ledger_its_questions_were_written_from():
    # run_final named logs/final-ledger-detail/<h>/, which the private chain never wrote: every
    # private grade crashed after its verdicts, at the claim check (2026-11-15)
    from experiments.z2.histories import FINAL_PRIVATE
    for h, history in FINAL_PRIVATE.items():
        ledger = F.references(h)["ledger"]
        assert ledger[ledger.index("--ledger") + 1] == history.ledger, h
