"""Cloud keys from .env (experiments/z2/profiles.py KeyPool, 2026-11-21).

Each key has its own call slots; a key at a usage limit or rejected is closed and the same call goes
through the other key; with every key closed calls wait; saving .env with a new key reopens it at
once; a key never reaches a call's identity.
"""

import os
import sys
import threading
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from experiments.lme.cloud_provider import ProviderAccessError  # noqa: E402
from experiments.z2 import profiles  # noqa: E402


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def write(path, text):
    path.write_text(text)
    os.utime(path, ns=(time.time_ns(), time.time_ns() + 1_000_000))   # a new stamp even within one tick


@pytest.fixture
def env(tmp_path):
    path = tmp_path / ".env"
    write(path, "# PROBE_API_KEY=old\nPROBE_API_KEY=key-a\nPROBE_API_KEY_2=key-b\nPROBE_MODEL=x\n")
    return path


def pool_for(path, per_key=2, clock=None):
    said = []
    return profiles.KeyPool(path, per_key=per_key, clock=clock or Clock(), say=said.append), said


class Fake:
    """A generator for one key: answers with its key, or raises what `fail` holds for it."""

    def __init__(self, key, fail, calls, gate=None):
        self.key, self.fail, self.calls, self.gate = key, fail, calls, gate

    def generate(self, *args, **kwargs):
        self.calls.append(self.key)
        if self.gate:
            self.gate.wait(5)
        exc = self.fail.get(self.key)
        if exc:
            raise exc
        return self.key


def pooled(pool, fail=None, gate=None):
    calls = []
    gen = profiles._Pooled("muse", pool, lambda key: Fake(key, fail or {}, calls, gate))
    return gen, calls


def test_reads_only_live_key_lines(env):
    assert profiles._key_lines(env) == {"PROBE_API_KEY": "key-a", "PROBE_API_KEY_2": "key-b"}


def test_each_key_has_its_own_slots(env):
    pool, _ = pool_for(env, per_key=2)
    taken = [pool.acquire() for _ in range(4)]
    assert sorted(line for line, _ in taken) == ["PROBE_API_KEY", "PROBE_API_KEY", "PROBE_API_KEY_2", "PROBE_API_KEY_2"]
    got = []
    t = threading.Thread(target=lambda: got.append(pool.acquire()), daemon=True)
    t.start()
    t.join(0.3)
    assert not got                                  # a fifth call waits: every slot is busy
    pool.release("PROBE_API_KEY_2")
    t.join(2)
    assert got == [("PROBE_API_KEY_2", "key-b")]


def test_two_keys_carry_calls_side_by_side(env):
    pool, _ = pool_for(env, per_key=1)
    gate = threading.Event()
    gen, calls = pooled(pool, gate=gate)
    threads = [threading.Thread(target=gen.generate, daemon=True) for _ in range(2)]
    for t in threads:
        t.start()
    deadline = time.time() + 2
    while len(calls) < 2 and time.time() < deadline:
        time.sleep(0.01)
    assert sorted(calls) == ["key-a", "key-b"]      # both in flight at once, one per key
    gate.set()
    for t in threads:
        t.join(2)


@pytest.mark.parametrize("kind,status", [("quota", 429), ("authentication", 401)])
def test_a_refused_key_closes_and_the_call_goes_on_the_other(env, kind, status):
    pool, said = pool_for(env)
    gen, calls = pooled(pool, fail={"key-a": ProviderAccessError("muse", kind, status, "limit reached")})
    assert {gen.generate() for _ in range(6)} == {"key-b"}
    assert calls.count("key-a") == 1                # tried once, then closed
    assert any("PROBE_API_KEY " in m and "WARNING" in m and "continuing on PROBE_API_KEY_2" in m for m in said)
    assert all("key-a" not in m and "key-b" not in m for m in said)   # never prints a key


def test_a_closed_key_reopens_after_the_wait(env):
    clock = Clock()
    pool, _ = pool_for(env, clock=clock)
    pool.close("PROBE_API_KEY", "key-a", "hit a usage limit")
    assert {pool.acquire()[0] for _ in range(2)} == {"PROBE_API_KEY_2"}
    clock.t += profiles.KEY_PAUSE
    assert pool.acquire()[0] == "PROBE_API_KEY"


def test_every_key_closed_waits_then_a_saved_key_continues(env):
    pool, said = pool_for(env)
    pool.close("PROBE_API_KEY", "key-a", "hit a usage limit")
    pool.close("PROBE_API_KEY_2", "key-b", "was rejected")
    got = []
    t = threading.Thread(target=lambda: got.append(pool.acquire()), daemon=True)
    t.start()
    t.join(0.3)
    assert not got and any("no usable cloud key" in m for m in said)
    write(env, "PROBE_API_KEY=key-a\nPROBE_API_KEY_2=key-new\n")     # the operator saves .env
    t.join(7)
    assert got == [("PROBE_API_KEY_2", "key-new")]


def test_one_key_left_carries_everything(env):
    write(env, "PROBE_API_KEY=key-a\nPROBE_API_KEY_2=\n")
    pool, _ = pool_for(env)
    gen, calls = pooled(pool)
    assert {gen.generate() for _ in range(5)} == {"key-a"}


def test_load_errors_are_left_to_the_retry(env):
    pool, _ = pool_for(env)
    busy = ProviderAccessError("muse", "quota", 429, "the cell is at capacity; retry shortly")
    gen, _ = pooled(pool, fail={"key-a": busy, "key-b": busy})
    with pytest.raises(ProviderAccessError):
        gen.generate()
    assert not pool.closed                          # the provider's load closes no key


def test_identity_never_holds_a_key(env, monkeypatch):
    monkeypatch.setenv("PROBE_API_KEY", "key-a")
    monkeypatch.setenv("PROBE_API_BASE_URL", "https://example.invalid/v1")
    for role in ("muse", "muse12", "luna", "deepseek"):
        assert "key-a" not in repr(profiles.metadata(role))


def test_a_rate_limited_key_waits_30_s_more_each_time_until_a_success(env):
    clock = Clock()
    pool, said = pool_for(env, clock=clock)
    for wait in (30, 60, 90, 120):
        pool.close("PROBE_API_KEY", "key-a", "hit a usage limit")
        clock.t += wait - 1
        assert pool.acquire()[0] == "PROBE_API_KEY_2"        # still resting
        pool.release("PROBE_API_KEY_2")
        clock.t += 1
        assert pool.acquire()[0] == "PROBE_API_KEY"          # reopened: one probe call, which bounces too
        pool.release("PROBE_API_KEY")
        assert any(f"closed for {wait} s" in m for m in said)
    pool.ok("PROBE_API_KEY")
    pool.close("PROBE_API_KEY", "key-a", "hit a usage limit")
    assert "closed for 30 s" in said[-1]                     # a success starts the waits over


def test_a_rejected_key_still_waits_ten_minutes_doubling(env):
    clock = Clock()
    pool, said = pool_for(env, clock=clock)
    for wait in (600, 1200):
        pool.close("PROBE_API_KEY", "key-a", "was rejected", rejected=True)
        assert f"closed for {wait} s" in said[-1]
        clock.t += wait
        assert pool.acquire()[0] == "PROBE_API_KEY"
        pool.release("PROBE_API_KEY")


def test_a_reopened_key_gets_one_call_until_one_succeeds(env):
    clock = Clock()
    pool, _ = pool_for(env, per_key=3, clock=clock)
    pool.close("PROBE_API_KEY", "key-a", "hit a usage limit")
    clock.t += profiles.KEY_PAUSE
    lines = [pool.acquire()[0] for _ in range(4)]
    assert lines.count("PROBE_API_KEY") == 1                 # one probe, the rest on the other key
    pool.ok("PROBE_API_KEY")
    pool.release("PROBE_API_KEY")
    assert [pool.acquire()[0] for _ in range(3)].count("PROBE_API_KEY") == 3   # full slots after a success


def test_calls_in_flight_bouncing_count_as_one_refusal(env):
    clock = Clock()
    pool, _ = pool_for(env, clock=clock)
    for _ in range(5):                                       # every in-flight call of the key comes back 429
        pool.close("PROBE_API_KEY", "key-a", "hit a usage limit")
    clock.t += profiles.KEY_PAUSE
    assert pool.acquire()[0] == "PROBE_API_KEY"              # one strike: reopens after the first wait
