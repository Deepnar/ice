"""Z2 decay overlay (spec D8/D10, §5 item 5): decay replayed from the event log.

Pure replay checks on synthetic events; the store-level check (default profile
reproduces a real checkpoint exactly) is `decay_overlay.py --validate`."""

from datetime import datetime, timedelta, timezone

import pytest

from experiments.z2 import decay_overlay as O
from src.api.config import settings
from src.workers.decay import per_cycle

T0 = datetime(2025, 1, 1, tzinfo=timezone.utc)


def row(day=0, tags=(), immune=False, bookmarked=False):
    return dict(timestamp=T0 + timedelta(days=day), topic_tags=list(tags), decay_immune=immune,
                decay_immune_until=None, is_bookmarked=bookmarked)


def decay(day, cycles, changed=(), job="decay_episodic"):
    return dict(event="decay", job=job, kwargs=dict(cycles=cycles), changed=list(changed),
                source_time=str(T0 + timedelta(days=day)))


def strengthen(*ids):
    return dict(event="strengthen", episodic_ids=list(ids), enabled=True)


def test_default_follows_the_jobs_arithmetic():
    rows = dict(a=row(), b=row(), c=row(tags=[O.CREATIVE]), d=row(day=9))
    events = [strengthen("b"), decay(10, 16)]
    s = O.trajectory(events, rows, {}, [], {})["episodic"]
    assert s["a"]["score"] == 1.0 * per_cycle(settings.decay_daily_unaccessed) ** 16
    assert s["b"]["score"] == 1.0 * per_cycle(settings.decay_daily_accessed) ** 16 and s["b"]["access"] == 1
    assert s["c"]["score"] == 1.0 * per_cycle(settings.decay_daily_creative) ** 16
    assert s["d"]["score"] == 1.0                     # under 7 days old at the pass


def test_immune_and_bookmarked_rows_never_decay_and_null_flags_do_not_either():
    rows = dict(a=row(immune=True), b=row(bookmarked=True), c=dict(row(), decay_immune=None))
    s = O.trajectory([decay(30, 96)], rows, {}, [], {})["episodic"]
    assert all(s[k]["score"] == 1.0 for k in "abc")


def test_rows_archive_then_go_cold_and_neutral_keeps_them_warm():
    rows = dict(a=row())
    events = [decay(8 + k, 96) for k in range(30)]
    live = O.trajectory(events, rows, {}, [], {})["episodic"]["a"]
    assert live["archived"] and not live["present"]
    neutral = O.trajectory(events, {}, dict(a=dict(timestamp=T0, topic_tags=[])), [],
                           O.PROFILES["neutral"])["episodic"]["a"]
    assert neutral == dict(score=1.0, access=0, archived=False, present=True)


def test_resurrection_restores_probation_only_where_the_row_was_cold():
    rows = dict(a=row())
    events = [decay(8 + k, 96) for k in range(30)] + [
        dict(event="resurrect", episodic_ids=["a"], score=settings.timescope_probation_score)]
    live = O.trajectory(events, rows, {}, [], {})["episodic"]["a"]
    assert live == dict(score=settings.timescope_probation_score, access=1, archived=False, present=True)
    kept = O.trajectory(events, rows, {}, [], O.PROFILES["neutral"])["episodic"]["a"]
    assert kept["score"] == 1.0 and kept["access"] == 0


def test_a_resurrected_row_that_decays_cold_again_is_reproduced_by_the_default_profile():
    """FINAL 2026-11-08, S9 cp-925: resurrected at turn 703, sent cold again before 925. The row is in
    cold storage at the checkpoint, so its flags are not in the store; they are the resurrect INSERT's
    (both FALSE). Read as None, the row never decayed again and validate refused the checkpoint."""
    cold = dict(a=row())                          # where the row is at the checkpoint: cold again
    resurrect = dict(event="resurrect", episodic_ids=["a"], score=settings.timescope_probation_score)
    events = [decay(8 + k, 96) for k in range(30)] + [resurrect] + [decay(40 + k, 96) for k in range(30)]
    target = O.trajectory(events, {}, cold, [], {})
    assert target["episodic"]["a"]["present"] is False
    assert O.validate(target, {}, cold, {})["mismatches"] == 0


def test_codex_usage_counts_applied_exposures_and_decays_only_live_changed_facts():
    events = [dict(event="fact_usage", fact_ids=["f", "g"], applied_ids=["f"]),
              decay(1, 16, changed=[("f", 1.0, 0.99)], job="decay_codex")]
    usage = O.trajectory(events, {}, {}, ["f", "g"], {})["usage"]
    assert usage == dict(f=1.0 * per_cycle(settings.codex_decay_daily, job="decay_codex") ** 16, g=0.0)
    assert O.trajectory(events, {}, {}, ["f", "g"], O.PROFILES["neutral"])["usage"] == dict(f=1.0, g=0.0)


def test_old_logs_without_applied_ids_and_unknown_profile_keys_are_refused():
    with pytest.raises(ValueError, match="applied_ids"):
        O.trajectory([dict(event="fact_usage", fact_ids=["f"])], {}, {}, ["f"], {})
    with pytest.raises(ValueError, match="cannot replay"):
        O.trajectory([], {}, {}, [], dict(procedural_stale_days=30))


def test_procedural_off_undoes_decay_retirements():
    events = [decay(1, 1, changed=[("p", True, False)], job="decay_procedural")]
    assert O.trajectory(events, {}, {}, [], {})["reactivate"] == []
    assert O.trajectory(events, {}, {}, [], O.PROFILES["neutral"])["reactivate"] == ["p"]


def test_a_row_decay_sent_cold_is_warmed_back_with_its_cluster_link():
    """FINAL 2026-11-08: _warm's cluster-link insert compared a uuid to a uuid[] row (ANY((SELECT ...))
    is the subquery form) and S9's read stopped at its first warm-from-cold row. The real round trip:
    ICE's own apply_decay sends the row cold, the overlay brings it back."""
    import os
    import uuid

    if not os.environ.get("ICE_TEST_DATABASE", "").startswith("ice_test_"):
        pytest.skip("Use disposable_database.py.")
    from src.api.db import SessionLocal
    from src.memory.models import ColdStorage, ContextCluster, Conversation, EpisodicClusterLink, EpisodicMemory
    from src.memory.source import single_provenance
    from src.workers.decay import apply_decay
    with SessionLocal() as db:
        cid, cluster_id = uuid.uuid4(), uuid.uuid4()
        db.add(Conversation(id=cid)); db.flush()
        db.add(ContextCluster(id=cluster_id, conversation_id=cid, name="Cobalt", embedding=[1.] + [0.] * 1023)); db.flush()
        raw = "Cobalt deployment note."
        row = EpisodicMemory(conversation_id=cid, batch_id=uuid.uuid4(), raw_text=raw, source_spans=single_provenance(raw, "user"),
                             embedding=[1.] + [0.] * 1023, context_reliance="Long_Term_Memory", idempotency_key=str(uuid.uuid4()),
                             timestamp=datetime.now(timezone.utc) - timedelta(days=100), decay_score=.001, is_archived=True)
        db.add(row); db.flush(); rid = row.id
        db.add(EpisodicClusterLink(cluster_id=cluster_id, episodic_id=rid)); db.commit()
        try:
            apply_decay(); db.expire_all()
            cold = db.get(ColdStorage, rid)
            assert cold is not None and list(cold.cluster_ids) == [cluster_id] and db.get(EpisodicMemory, rid) is None
            O._warm(db, str(rid), dict(score=.5, access=2, archived=False)); db.commit(); db.expire_all()
            back = db.get(EpisodicMemory, rid)
            assert back is not None and back.decay_score == pytest.approx(.5) and back.access_count == 2 and not back.is_archived
            assert db.query(EpisodicClusterLink).filter_by(episodic_id=rid, cluster_id=cluster_id).count() == 1
            assert db.get(ColdStorage, rid) is None
        finally:
            db.rollback()
            db.query(EpisodicClusterLink).filter_by(episodic_id=rid).delete(synchronize_session=False)
            db.query(EpisodicMemory).filter_by(conversation_id=cid).delete(synchronize_session=False)
            db.query(ColdStorage).filter_by(conversation_id=cid).delete(synchronize_session=False)
            db.query(ContextCluster).filter_by(id=cluster_id).delete(synchronize_session=False)
            db.query(Conversation).filter_by(id=cid).delete(synchronize_session=False); db.commit()
