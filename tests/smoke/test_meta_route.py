"""Muse from Meta directly (experiments/z2/meta_route.py, 2026-12-16): the spending limit holds with many calls in
flight, unknown costs count in full, the deadline and a dearer model stop everything. No network, no key."""
import datetime as dt
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.lme.cloud_provider import CloudCompletionError, ProviderAccessError  # noqa: E402
from experiments.z2 import meta_route as R  # noqa: E402
from experiments.z2 import profiles  # noqa: E402

MODEL = "muse-spark-1.3-contributor"
EARLY = lambda: dt.datetime(2026, 12, 16, 6, tzinfo=dt.timezone.utc)
ASK = [{"role": "user", "content": "x" * 1000}]


def reply(n_in=1000, n_out=10_000, served=MODEL):
    return SimpleNamespace(text="ok", usage=dict(input_tokens=n_in, output_tokens=n_out, served_model=served))


def call(real, tmp_path, now=EARLY, sleeps=None):
    book = R.Ledger(tmp_path / "spend.json")
    return book, R.guarded(real, MODEL, ledger=book, now=now, sleep=(sleeps.append if sleeps is not None else lambda s: None))


def test_the_limit_holds_with_many_calls_in_flight(tmp_path, monkeypatch):
    monkeypatch.setenv("ICE_META_CAP_INR", "5")
    sent = []
    book, generate = call(lambda m, **k: (sent.append(1), reply(n_in=1000, n_out=16_000))[1], tmp_path)

    def one(_):
        try:
            generate(ASK, max_output_tokens=16_000)
            return True
        except SystemExit:
            return False
    with ThreadPoolExecutor(40) as pool:
        ok = sum(pool.map(one, range(400)))
    d = book.read()
    assert 0 < ok == len(sent) < 400 and d["held"] == {} and "spending limit" in d["stopped"]
    assert d["spent_usd"] * R.INR_PER_USD <= 5


def test_the_limit_can_only_be_lowered(monkeypatch):
    monkeypatch.setenv("ICE_META_CAP_INR", "99999")
    assert R.cap_usd() * R.INR_PER_USD == pytest.approx(2500)


def test_real_tokens_are_charged_and_unknown_costs_in_full(tmp_path):
    book, generate = call(lambda m, **k: reply(), tmp_path)
    generate(ASK, max_output_tokens=16_000)
    assert book.read()["spent_usd"] == pytest.approx((1000 * .10 + 10_000 * .20) / 1e6)

    def lost(m, **k):
        raise TimeoutError("no reply")
    book, generate = call(lost, tmp_path / "b")
    with pytest.raises(TimeoutError):
        generate(ASK, max_output_tokens=16_000)
    assert book.read()["spent_usd"] == pytest.approx((1500 * .10 + 16_000 * .20) / 1e6)


def test_a_cut_answer_is_charged_by_its_receipt(tmp_path):
    def cut(m, **k):
        raise CloudCompletionError("cut", receipt=dict(usage=dict(input_tokens=1000, output_tokens=16_000)))
    book, generate = call(cut, tmp_path)
    with pytest.raises(CloudCompletionError):
        generate(ASK, max_output_tokens=16_000)
    assert book.read()["spent_usd"] == pytest.approx((1000 * .10 + 16_000 * .20) / 1e6)


def test_a_rate_limit_waits_and_costs_nothing(tmp_path):
    answers, sleeps = [ProviderAccessError("meta", "quota/rate-limit", 429, "too many requests"), reply()], []

    def real(m, **k):
        out = answers.pop(0)
        if isinstance(out, Exception):
            raise out
        return out
    book, generate = call(real, tmp_path, sleeps=sleeps)
    generate(ASK, max_output_tokens=16_000)
    d = book.read()
    assert any(s >= 5 for s in sleeps) and d["calls"] == 2
    assert d["spent_usd"] == pytest.approx(0.0021)


@pytest.mark.parametrize("real, now, why", [
    (lambda m, **k: reply(), lambda: R.STOP_AT, "21:25"),
    (lambda m, **k: reply(served="muse-spark-1.3"), EARLY, "may cost more"),
    (lambda m, **k: (_ for _ in ()).throw(ProviderAccessError("meta", "authentication", 403, "no")), EARLY, "refused the key"),
])
def test_what_stops_every_process(tmp_path, real, now, why):
    book, generate = call(real, tmp_path, now=now)
    with pytest.raises(SystemExit):
        generate(ASK, max_output_tokens=16_000)
    assert why in book.read()["stopped"]
    _, other = call(lambda m, **k: pytest.fail("sent after a stop"), tmp_path)
    with pytest.raises(SystemExit):
        other(ASK, max_output_tokens=16_000)


def test_a_killed_process_is_counted_in_full_and_a_broken_ledger_refuses(tmp_path):
    path = tmp_path / "spend.json"
    gone = subprocess.Popen(["true"])
    gone.wait()
    path.write_text(json.dumps(dict(spent_usd=1.0, held={"a": [gone.pid, 0.5]})))
    assert R.Ledger(path).read()["spent_usd"] == pytest.approx(1.5)
    path.write_text("{half")
    with pytest.raises(ValueError):
        R.Ledger(path).read()


def test_only_the_two_muse_roles_move_and_only_when_asked(monkeypatch):
    monkeypatch.delenv("ICE_MUSE_ROUTE", raising=False)
    assert profiles.profile("muse").api_key_env == "PROBE_API_KEY"
    monkeypatch.setenv("ICE_MUSE_ROUTE", "meta")
    for role, model in R.MODELS.items():
        meta = profiles.metadata(role)
        assert (meta["model"], meta["base_url"], meta["requires_session_header"]) == (model, R.BASE_URL, False)
        assert profiles.Z2_PROFILES[role].model == model             # the same model as the answers already saved
    assert profiles.profile("deepseek").api_key_env == "PROBE_API_KEY" and profiles.cloud_key_count() == 1


def test_openrouter_is_pinned_to_meta_at_todays_price(monkeypatch):
    monkeypatch.setenv("ICE_MUSE_ROUTE", "openrouter")
    meta = profiles.metadata("muse12")
    assert (meta["model"], meta["base_url"]) == ("muse-spark-1.2-contributor", "https://openrouter.ai/api/v1")
    seen = {}
    inner = SimpleNamespace(responses=SimpleNamespace(create=lambda **k: seen.update(k)))
    R._ThroughOpenRouter(inner).responses.create(model=MODEL, input=[], max_output_tokens=5)
    assert seen["model"] == "meta/" + MODEL and seen["max_output_tokens"] == 5
    assert seen["extra_body"]["provider"] == dict(only=["meta"], allow_fallbacks=False,
                                                  max_price=dict(prompt=0.10, completion=0.20))
    assert R.cost(MODEL, dict(input_tokens=1000, output_tokens=0, cost=0.5)) == 0.5      # the dearer of the two counts


def test_too_many_calls_at_once_waits_but_an_empty_balance_stops(tmp_path, monkeypatch):
    monkeypatch.setenv("ICE_MUSE_ROUTE", "openrouter")
    replies = [ProviderAccessError("o", "quota", 402, "{'metadata': {'reason': 'in_flight_budget_exhausted'}}"),
               ProviderAccessError("o", "quota", 429, "new accounts are limited to 60 requests until credits settle"),
               reply(), ProviderAccessError("o", "quota", 402, "Insufficient credits")]

    def real(m, **k):
        out = replies.pop(0)
        if isinstance(out, Exception):
            raise out
        return out
    book, generate = call(real, tmp_path, sleeps=[])
    assert generate(ASK, max_output_tokens=16_000).text == "ok"
    d = book.read()
    assert d["rpm"][MODEL] <= 57 and d["most"][MODEL] == 57 and not d["stopped"]
    with pytest.raises(SystemExit):
        generate(ASK, max_output_tokens=16_000)
    assert "credit is used up" in book.read()["stopped"]


def test_the_pace_rises_with_answers_to_its_ceiling(tmp_path, monkeypatch):
    for name, top in (("openrouter", 600), ("meta", 140)):
        monkeypatch.setenv("ICE_MUSE_ROUTE", name)
        book, generate = call(lambda m, **k: reply(1, 1), tmp_path / name)
        generate(ASK, max_output_tokens=10)
        assert book.read()["rpm"][MODEL] == (120.5 if name == "openrouter" else 140)
        book._edit(lambda d: d["rpm"].update({MODEL: top}))
        generate(ASK, max_output_tokens=10)
        assert book.read()["rpm"][MODEL] == top


def test_an_empty_reply_without_tokens_is_asked_again(tmp_path):
    replies = [SimpleNamespace(text="", usage=None), reply(), SimpleNamespace(text="", usage=dict(input_tokens=1, output_tokens=1))]
    book, generate = call(lambda m, **k: replies.pop(0), tmp_path)
    assert generate(ASK, max_output_tokens=10).text == "ok" and book.read()["calls"] == 2
    assert generate(ASK, max_output_tokens=10).text == "" and not replies         # the model's own empty answer stands


def test_the_memory_systems_verdicts_are_their_own_stages(tmp_path):
    from experiments.z4 import run_z4
    stages = {s.key: s for s in run_z4.z4_verdict_stages()}
    assert len(stages) == 18 + 42 - 6 and "verdict-z44p-mem0-S1" not in stages
    ctx = SimpleNamespace(dir=ROOT / "logs" / "z4-run-main")
    stage = stages["verdict-z4-amem-STORY"]
    assert "--verdicts-only" in stage.cmd_args(ctx, stage.out(ctx)) and stage.out(ctx).name == "verdict-z4-amem-STORY"
