"""Paper 2's appendix on ICE states the frozen system's settings: each one printed there must equal its default at the tag."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _frozen():
    return subprocess.run(["git", "show", "v3-z3-freeze:src/api/config.py"], cwd=ROOT, capture_output=True, text=True,
                          check=True).stdout


def test_every_setting_printed_is_the_frozen_default():
    tex = (ROOT / "experiments/paper2/appendix_ice.tex").read_text()
    printed = {m[0].replace(r"\_", "_"): m[1].strip() for m in re.findall(r"\\texttt\{([a-z0-9_\\]+)\} & ([^&\\]+)", tex)}
    assert len(printed) >= 38
    cfg = _frozen()
    for name, value in printed.items():
        m = re.search(rf"^    {name}: [^=\n]+= (?:Field\(default=)?\"?([^,\s)\"]+)", cfg, re.M)
        assert m, name
        got = m.group(1).replace("_", "") if re.fullmatch(r"[\d_.]+", m.group(1)) else m.group(1)
        assert (float(got) == float(value)) if re.fullmatch(r"[\d.]+", value) else got == value, (name, value, got)


def test_every_part_said_to_be_off_is_off_at_the_tag():
    cfg = _frozen()
    for name in ("turn_summaries_in_reads", "procedural_memory_enabled", "conversation_notes_enabled", "batch_summaries_enabled",
                 "retrieval_auto_cluster_scope", "retrieval_coverage_enabled"):
        assert re.search(rf"^    {name}: bool = False", cfg, re.M), name
    assert re.search(r"^    retrieval_max_per_conversation: int \| None = None", cfg, re.M)
