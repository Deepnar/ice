"""FINAL human check of the judge (pre-registration revision 12): strata, claims shown, kappa."""

import random

from experiments.final import human_sample as H


def test_stratum_puts_never_said_first_then_invented_then_none():
    assert H.stratum(dict(abstention_expected=True, claims={"x": "confirmed_invented"})) == "never_said"
    assert H.stratum(dict(claims={"x": "in_ledger", "y": "confirmed_invented"})) == "invented"
    assert H.stratum(dict(claims={"x": "in_ledger"})) == "none"
    assert H.stratum(dict(claims={})) is None                  # no claims: not sampled


def test_shown_claims_take_two_invented_then_accepted_and_are_seeded():
    v = dict(unsupported_claims=list("abcdef"),
             claims=dict(a="confirmed_invented", b="confirmed_invented", c="confirmed_invented",
                         d="in_ledger", e="ledger_miss", f="pending"))
    shown = H.shown_claims(v, random.Random(0))
    assert len(shown) == H.CLAIMS_SHOWN
    assert sum(v["claims"][c] == "confirmed_invented" for c in shown) == 2
    assert "f" not in shown                                    # a pending claim is never shown
    assert shown == H.shown_claims(v, random.Random(0))


def test_kappa():
    assert H.kappa(["correct", "incorrect"], ["correct", "incorrect"]) == 1.0
    assert H.kappa(["correct", "incorrect"], ["incorrect", "correct"]) < 0
