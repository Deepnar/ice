"""The judge's SOURCES must carry text for every key that cites a passage (TRAPS 164).

FINAL's synthetic answer keys cite by turn and role only; grade.load fills each from the history
before grading. A key that cites passages but would reach the judge with SOURCES empty fails."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.z2 import grade as G  # noqa: E402

SYNTHETIC = [f"S{i}" for i in range(1, 10)]


def test_sources_refuses_a_citing_key_without_text():
    with pytest.raises(ValueError):
        G.sources(dict(citations=[dict(turn=3, role="user")]))


def test_sources_keeps_quoted_and_uncited_keys():
    assert G.sources(dict(citations=[])) == []
    assert G.sources(dict(citations=[dict(turn=1, role="user", quote="hi")])) == [dict(turn=1, role="user", text="hi")]


def test_fill_quotes_takes_that_side_of_that_turn():
    originals = [dict(turn_number=1, prompt="u1", response="a1"),
                 dict(turn_number=2, prompt="u2", response="a2")]
    keys = [dict(reference=dict(citations=[dict(turn=2, role="assistant"), dict(turn=1, role="user", quote="kept")]))]
    G.fill_quotes(keys, originals)
    assert [c["quote"] for c in keys[0]["reference"]["citations"]] == ["a2", "kept"]


@pytest.mark.parametrize("history", SYNTHETIC)
def test_every_synthetic_key_reaches_the_judge_with_text(history):
    from experiments.z2.ledger import load_history
    path = ROOT / "experiments/synth/plans" / f"{history}.final-occurrences.json"
    keys = G.fill_quotes(json.loads(path.read_text()), load_history(history))
    citing = [k for k in keys if k["reference"].get("citations")]
    assert citing
    assert all(G.sources(k["reference"]) for k in citing)
