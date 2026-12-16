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


def test_the_category_table_reads_mem0s_headings_by_what_they_mean(monkeypatch):
    class N:
        rows = []
    out = G.locomo_category_table(N)
    mem0 = next(line for line in out.splitlines() if line.startswith("Mem0 &"))
    # printed as single-hop 38.72, multi-hop 28.64, open-domain 47.65, temporal 48.93; columns here are 1 multi, 2 time, 3 open, 4 single
    assert mem0.endswith(r"& 38.72 & 48.93 & 28.64 & 47.65 \\")


def test_a_history_is_named_in_the_first_cell_only():
    assert G.named("A & 1 & A \\\\\nB & 2 \\\\\nBest & 3") == "FICTION & 1 & A \\\\\nWORLD & 2 \\\\\nBest & 3"


def test_every_comparison_table_names_its_winner(monkeypatch):
    """The best of each block is bold; a ceiling is not, and runs with different prompts or judges are not ranked together."""
    monkeypatch.setitem(G.BEST_OF, "x", ("col", {1: "max"}, G.HEADING))
    out = G.bold_best("x", _table(r"\multicolumn{4}{l}{one} \\", r"ICE & 50.1 & & \\", r"Other & 60.2 & & \\",
                                  r"\multicolumn{4}{l}{two} \\", r"ICE & 40.0 & & \\", r"Only the evidence & 99.0 & & \\", r"Third & 30.0 & & \\"), {})
    assert out.count(r"\Best") == 2 and r"\Best{60.2}" in out and r"\Best{40.0}" in out
    monkeypatch.setitem(G.BEST_OF, "y", ("same", (1, 2), (3,)))
    out = G.bold_best("y", _table(r"ICE & p & j & 70.0 \\", r"Vector & p & j & 80.0 \\", r"ICE & q & j & 90.0 \\", r"ICE, 2K & q & j & 91.0 \\"), {})
    assert out.count(r"\Best") == 1 and r"\Best{80.0}" in out                # one system alone has no winner


def test_no_table_of_systems_is_left_without_a_winner():
    for name in G.BEST_OF:
        assert r"\Best" in (G.ROOT / f"experiments/paper2/generated/tables/{name}.tex").read_text(), name
