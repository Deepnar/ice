"""ICE_JUDGE_WORKERS: how many judging calls a lane keeps in flight (2026-11-17).

Unset means 4, the value every grader used before; a lane started with it gets that number; a value
outside 1-32, or not a number, stops the process at once rather than running at some other width.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from experiments.z2.bg_audit import judge_workers  # noqa: E402


def test_unset_keeps_four(monkeypatch):
    monkeypatch.delenv("ICE_JUDGE_WORKERS", raising=False)
    assert judge_workers() == 4


def test_blank_keeps_four(monkeypatch):
    monkeypatch.setenv("ICE_JUDGE_WORKERS", " ")
    assert judge_workers() == 4


@pytest.mark.parametrize("raw,n", [("1", 1), ("6", 6), (" 8 ", 8), ("16", 16), ("32", 32)])
def test_a_lane_gets_its_number(monkeypatch, raw, n):
    monkeypatch.setenv("ICE_JUDGE_WORKERS", raw)
    assert judge_workers() == n


@pytest.mark.parametrize("raw", ["0", "33", "-2", "six", "6.5"])
def test_a_bad_value_stops_the_lane(monkeypatch, raw):
    monkeypatch.setenv("ICE_JUDGE_WORKERS", raw)
    with pytest.raises(ValueError):
        judge_workers()
