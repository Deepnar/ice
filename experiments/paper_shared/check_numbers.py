"""Fail the build on a result typed by hand in papers 2 or 3 (every result comes through \\R{key}).

Scans a paper's body for numbers outside \\R{...}: a decimal number, or a percentage, or a number with a
thousands separator is a hand-typed result unless allowlisted (a year, a model size, a section's own
count) in <paper>/allowed_numbers.txt with a reason. Unknown \\R keys are caught by LaTeX itself.

    uv run --no-sync python experiments/paper_shared/check_numbers.py experiments/paper2/body.tex
exit 1 when any unexplained number is found.
"""
import re
import sys
from pathlib import Path

SUSPECT = re.compile(r"(?<![\w\\.])(\d{1,3}(?:\{?,\}?\d{3})+|\d+\.\d+|\d+(?:\.\d+)?\\?%)(?![\w])")


def strip(tex):
    tex = re.sub(r"(?<!\\)%.*", "", tex)                                # comments
    tex = re.sub(r"\\RA?\{[^}]*\}", "", tex)                               # generated results
    tex = re.sub(r"\\(label|ref|cref|Cref|cite[pt]?|eqref|input|include|url|href|includegraphics)(\[[^\]]*\])?\{[^}]*\}", "", tex)
    tex = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", "", tex, flags=re.S)
    tex = re.sub(r"[0-9.]+(cm|mm|pt|em|ex|in|\\columnwidth|\\textwidth|\\linewidth)", "", tex)
    return tex


def main(path):
    path = Path(path)
    allowed_file = path.parent / "allowed_numbers.txt"
    allowed = set()
    if allowed_file.exists():
        allowed = {line.split("#")[0].strip() for line in allowed_file.read_text().splitlines() if line.split("#")[0].strip()}
    bad = []
    for n, line in enumerate(strip(path.read_text()).splitlines(), 1):
        for m in SUSPECT.finditer(line):
            tok = m.group(1).replace("{,}", ",").replace("\\%", "%")
            if tok not in allowed:
                bad.append((n, tok, line.strip()[:90]))
    for n, tok, line in bad:
        print(f"{path}:{n}: hand-typed number {tok!r} — use \\R{{key}} or allowlist it with a reason | {line}")
    print(f"{len(bad)} hand-typed number(s) in {path}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
