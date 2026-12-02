"""The papers' generated tables: the best value is bold whoever holds it, references and token columns never are,
and ICE's rows carry the shading macro (which only paper 2 makes visible)."""
from experiments.paper_shared import generate_numbers as G

PLAIN = {"a": "88.9", "b": "91.2", "c": "14.3", "d": "4.1", "t1": "1,200", "t2": "900"}


def _table(*rows):
    return "\n".join([r"\begin{tabular}{lrrr}", r"\toprule", r"System & ACC & Lost & Tokens \\", r"\midrule", *rows,
                      r"\bottomrule", r"\end{tabular}"])


def test_best_is_bold_whoever_holds_it_and_lower_can_be_better(monkeypatch):
    monkeypatch.setitem(G.MARKS, "x", ("col", {1: "max", 2: "min"}, (), {}))
    out = G.mark_table("x", _table(r"ICE & \R{a} & \R{c} & \R{t1} \\", r"Plain vector & \R{b} & \R{d} & \R{t2} \\"), PLAIN)
    assert r"\OursRow ICE & \R{a} & \R{c} & \R{t1}" in out                  # ours, shaded, not bolded
    assert r"Plain vector & \Best{\R{b}} & \Best{\R{d}} & \R{t2}" in out    # the winner; tokens never marked


def test_reference_rows_are_never_bold_and_ties_are_all_bold(monkeypatch):
    monkeypatch.setitem(G.MARKS, "x", ("col", "max", ("Oracle (evidence only)",), {}))
    out = G.mark_table("x", _table("ICE & 90.0 (5) & 1.0 & 2.0 \\\\", "Full context & 90.0 (5) & 0.5 & 1.0 \\\\",
                                   "Oracle (evidence only) & 99.0 (5) & 9.0 & 9.0 \\\\"), {})
    assert out.count(r"\Best{90.0} (5)") == 2 and r"\Best{99.0}" not in out
    assert "\\midrule\nOracle" in out


def test_systems_as_columns_shade_ice_and_bold_per_row(monkeypatch):
    monkeypatch.setitem(G.MARKS, "x", ("row", "max", (), {}))
    body = _table("S4 & 84.9 & 91.9 & 78.0 \\\\").replace("System & ACC & Lost & Tokens", "History & ICE & Plain vector & Long context")
    assert r"S4 & \OursCell 84.9 & \Best{91.9} & 78.0" in G.mark_table("x", body, {})


def test_tables_beside_published_numbers_have_no_bold_rule():
    assert G.MARKS["locomo_published"][1] == {} and G.MARKS["locomo_4omini"][1] == {}
