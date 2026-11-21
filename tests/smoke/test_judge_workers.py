"""How many judging calls a lane keeps in flight (2026-11-17; per cloud key since 2026-11-21).

Unset means 32 per cloud key in .env (two keys: 64, each key its own 32); ICE_JUDGE_WORKERS on a
lane's command sets the number per key; a value outside 1-32, or not a number, stops the process at
once rather than running at some other width.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from experiments.z2 import profiles  # noqa: E402
from experiments.z2.bg_audit import judge_workers  # noqa: E402


@pytest.fixture
def env_file(tmp_path, monkeypatch):
    path = tmp_path / ".env"
    monkeypatch.setattr("experiments.lme.cloud_provider.MAIN_ENV", path)
    return path


@pytest.mark.parametrize("text,keys", [
    ("", 1),                                                   # no key: 1, the run fails on its first call
    ("PROBE_API_KEY=a\n", 1),
    ("PROBE_API_KEY=a\nPROBE_API_KEY_2=b\n", 2),
    ("PROBE_API_KEY=a\nPROBE_API_KEY_2=\n", 1),                # a blank line is no key
    ("PROBE_API_KEY=a\n# PROBE_API_KEY_2=b\n", 1),             # nor is a commented one
    ("# PROBE_API_KEY=old\nPROBE_API_KEY=a\nPROBE_API_KEY_2='b'\n", 2),
])
def test_unset_is_32_per_key(env_file, monkeypatch, text, keys):
    env_file.write_text(text)
    monkeypatch.delenv("ICE_JUDGE_WORKERS", raising=False)
    assert profiles.cloud_key_count() == keys
    assert judge_workers() == 32 * keys


@pytest.mark.parametrize("raw,n", [("1", 1), (" 8 ", 8), ("16", 16), ("32", 32)])
def test_a_lane_sets_its_number_per_key(env_file, monkeypatch, raw, n):
    env_file.write_text("PROBE_API_KEY=a\nPROBE_API_KEY_2=b\n")
    monkeypatch.setenv("ICE_JUDGE_WORKERS", raw)
    assert judge_workers() == 2 * n


@pytest.mark.parametrize("raw", ["0", "33", "-2", "six", "6.5"])
def test_a_bad_value_stops_the_lane(env_file, monkeypatch, raw):
    env_file.write_text("PROBE_API_KEY=a\n")
    monkeypatch.setenv("ICE_JUDGE_WORKERS", raw)
    with pytest.raises(ValueError):
        judge_workers()
