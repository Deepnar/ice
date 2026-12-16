"""The window split of the LSREP tables: what long context's saved prompt held, not a distance in tokens (experiments/final/long_window.py)."""
import json

from experiments.final import union as U
from experiments.final.long_window import side


def test_side_asks_for_every_turn_the_current_value_needs():
    key = lambda *cites: dict(checkpoint_turn=100, reference=dict(citations=[dict(turn=t, current=now) for t, now in cites]))
    assert side(key((60, True), (90, True)), 50) == "in"
    assert side(key((40, True), (90, True)), 50) == "out"                    # part of it is not enough
    assert side(key((40, False), (90, True)), 50) == "in"                    # the replaced value's turn does not count
    assert side(key(), 50) is None


def test_the_saved_split_covers_the_tables_and_holds_no_text():
    held = json.loads(U.LONG_WINDOW.read_text())
    assert {k.split("|")[0] for k in held} == {*U.REAL, *U.PRIVATE, *U.SYNTHETIC}
    assert all(isinstance(first, int) and where in ("in", "out", None) for first, where in held.values())
