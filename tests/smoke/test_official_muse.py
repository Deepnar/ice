"""Revision 37: which of FINAL's Muse answers go to the official and field judges (no model call)."""
import collections

from experiments.final import official_judges as O
from experiments.final import run_final as F


def test_the_stages_call_the_new_actions():
    stages = {s.key: s for s in F.muse_official_stages()}
    assert list(stages) == ["lme-muse-baselines", "locomo-j-final"]
    assert O.J_SETUPS["final"][1] == "gpt4omini-json" and O.J_SETUPS["final"][2] == O.J_ALL_JUDGE.name


def test_icelme_is_not_judged_twice_and_every_system_is_named():
    assert "full" not in O.MUSE_BASELINES                 # revision 30 judged ICE's
    assert set(O.J_ALL_SYSTEMS) == set(F.MEMORY_SYSTEMS)


def test_items_are_unique_and_cover_every_condition(monkeypatch, tmp_path):
    import json
    for sid in O.LOCOMO_SIDS:
        occ = tmp_path / f"logs/final-locomo/{sid}"
        occ.mkdir(parents=True)
        (occ / "occurrences.json").write_text(json.dumps([
            dict(family="f", checkpoint_turn=1, repeat_index=0, category=c, question="q", reference=dict(answer="a")) for c in (1,)]))
    monkeypatch.setattr(O, "ROOT", tmp_path)
    monkeypatch.setattr("experiments.locomo.grade.contexts",
                        lambda units, answers: [(dict(condition=c, ask=dict(id="f@1#0")), dict(finish="complete", text="t"))
                                                for c in (("full_default", "recent_only") if "local-read" in str(units) else ("system",))])
    items = list(O.locomo_final_items())
    assert len({i[0] for i in items}) == len(items)
    by = collections.Counter(i[1] for i in items)
    assert "recent_only" not in by and by["full_default"] == len(O.LOCOMO_SIDS)
